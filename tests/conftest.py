import base64
import json
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in ('fx', 'editor', 'sound', 'paperfilm', ''):
    sys.path.insert(0, str(ROOT / p))
SR = 16000


def pytest_configure(config):
    config.addinivalue_line('markers', 'slow: draws pictures or a film; leave out with -m "not slow"')


def chrome():
    """True when effects can be drawn here."""
    if not (ROOT / 'fx/node_modules').exists():
        return False
    try:
        return (
            subprocess.run(['node', str(ROOT / 'fx/lib/where-chrome.mjs')], capture_output=True).returncode
            == 0
        )
    except OSError:
        return False


def tones(words, seconds):
    """A stand-in for a voice: a humming tone wherever a word is said, silence elsewhere."""
    t = np.arange(int(seconds * SR)) / SR
    x = np.zeros(len(t))
    for k, w in enumerate(words):
        on = (t >= w['s']) & (t < w['e'])
        x[on] = 0.3 * np.sin(2 * np.pi * (170 + 25 * (k % 3)) * t[on]) + 0.1 * np.sin(2 * np.pi * 640 * t[on])
    return x.astype(np.float32)


def write_sound(path, x):
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(path)],
        input=np.asarray(x, np.float32).tobytes(),
        check=True,
    )
    return path


def say(text, pause=0.8):
    """(sound, alignment) for a text, the way ElevenLabs answers: a time for every letter.

    0.05 s a letter, `pause` seconds after a full stop. [directions] take no time.
    """
    letters, starts, ends, words = [], [], [], []
    t, inside, start = 0.1, False, None
    for c in text + ' ':
        inside = inside or c == '['
        long = 0 if inside else 0.05
        if long and not c.isspace() and start is None:
            start = t
        if c.isspace() and start is not None:
            words.append(dict(s=start, e=t))
            long = pause if letters[-1] in '.!?' else 0.05
            start = None
        letters.append(c)
        starts.append(round(t, 4))
        t += long
        ends.append(round(t, 4))
        inside = inside and c != ']'
    alignment = dict(
        characters=letters[:-1],
        character_start_times_seconds=starts[:-1],
        character_end_times_seconds=ends[:-1],
    )
    return tones(words, t + 0.2), alignment


ANSWERS = {  # what the real service sends, by the voice id asked for
    'wrong-key': (401, dict(detail=dict(status='invalid_api_key', message='Invalid API key'))),
    'no-credits': (
        401,
        dict(
            detail=dict(
                status='quota_exceeded',
                message='This request exceeds your quota of 10000. You have 12 credits remaining.',
            )
        ),
    ),
    'no-voice': (404, dict(detail=dict(status='voice_not_found', message='A voice was not found.'))),
    'odd-field': (422, dict(detail=[dict(loc=['body', 'text'], msg='field required')])),
    'broken': (500, '<html>oops</html>'),
    'no-sound': (200, dict(alignment=None)),
}


class FakeService(BaseHTTPRequestHandler):
    """Answers like POST /v1/text-to-speech/{voice}/with-timestamps. The real service is never called in tests."""

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.asked.append(dict(path=self.path, key=self.headers['xi-api-key'], **body))
        voice = re.match(r'/v1/text-to-speech/([^/]+)/with-timestamps', self.path)[1]
        if voice in ANSWERS:
            return self.answer(*ANSWERS[voice])
        x, alignment = say(body['text'])
        mp3 = subprocess.run(
            ['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-f', 'mp3', '-'],
            input=x.tobytes(),
            capture_output=True,
            check=True,
        ).stdout
        self.answer(200, dict(audio_base64=base64.b64encode(mp3).decode(), alignment=alignment))

    def answer(self, code, data):
        text = (data if isinstance(data, str) else json.dumps(data)).encode()
        self.send_response(code)
        self.send_header('Content-Length', str(len(text)))
        self.end_headers()
        self.wfile.write(text)

    def log_message(self, *a):
        pass


@pytest.fixture
def service(monkeypatch):
    """A local stand-in for ElevenLabs. service.asked lists what was sent to it."""
    import voice

    server = HTTPServer(('127.0.0.1', 0), FakeService)
    server.asked = []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    address = f'http://127.0.0.1:{server.server_port}'
    monkeypatch.setattr(voice, 'API', address)
    monkeypatch.setenv('ELEVENLABS_URL', address)
    monkeypatch.setenv('ELEVENLABS_API_KEY', 'test-key')
    monkeypatch.setenv('no_proxy', '127.0.0.1')
    yield server
    server.shutdown()
    server.server_close()
