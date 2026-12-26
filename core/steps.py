"""Remembers finished steps, so a second run only does what changed.

  steps = Steps(folder)
  if steps.needed('words', [video, lang], makes=[folder/'words-raw.json']):
      ...do it...
      steps.finished('words')

A step is done again when its inputs, or the files it made, changed or are gone.
"""

import hashlib
import json
from pathlib import Path


def stamp(value):
    """A short name for a value; a file counts by its size and time, not by reading it all."""
    if isinstance(value, Path):
        if not value.exists():
            return f'{value.name} is missing'
        s = value.stat()
        return f'{value.name} {s.st_size} {s.st_mtime_ns}'
    return value


class Steps:
    def __init__(self, folder):
        self.file = Path(folder) / '.steps.json'
        try:
            self.known = json.loads(self.file.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            self.known = {}
        self.open = {}

    def needed(self, name, inputs, makes=()):
        text = json.dumps([stamp(v) for v in inputs], ensure_ascii=False, sort_keys=True, default=str)
        key = hashlib.sha1(text.encode()).hexdigest()
        old = self.known.get(name)
        if old and old['key'] == key and all(Path(f).exists() for f in makes):
            print(f'{name}: kept from last time', flush=True)
            return False
        self.open[name] = key
        return True

    def finished(self, name, **notes):
        self.known[name] = dict(key=self.open.pop(name, ''), **notes)
        self.file.write_text(json.dumps(self.known, ensure_ascii=False, indent=1), encoding='utf-8')

    def note(self, name, key):
        return self.known.get(name, {}).get(key)
