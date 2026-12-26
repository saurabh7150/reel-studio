"""What a tool says at its end, and steps that are kept."""

import json
import os
import subprocess

import pytest

from core import report
from core.steps import Steps, stamp


@pytest.fixture
def result(tmp_path, monkeypatch):
    f = tmp_path / 'result.json'
    monkeypatch.setenv('STUDIO_RESULT', str(f))
    monkeypatch.setattr(report, '_warnings', [])
    return lambda: json.loads(f.read_text(encoding='utf-8'))


def ends_with(main):
    with pytest.raises(SystemExit) as end:
        report.run(main)
    return end.value.code


def test_done(result, capsys):
    report.warn('look here')
    ok = report.done(
        files=dict(film='a.mp4', none=None), checks=[dict(name='size', ok=False, value='1x1')], next='go'
    )
    assert ok is False
    assert result() == dict(
        ok=False,
        files=dict(film='a.mp4'),
        checks=[dict(name='size', ok=False, value='1x1')],
        warnings=['look here'],
        next='go',
    )
    assert 'FIX  size: 1x1' in capsys.readouterr().out


def test_a_stop_gives_problems_and_the_next_step(result, capsys):
    def main():
        problem = dict(where='scene 1', problem='is empty', fix='write it')
        raise report.Stop('Two mistakes', next='fix them', problems=[problem], files=dict(a='b'))

    assert ends_with(main) == 2
    assert result()['error'] == 'Two mistakes' and result()['next'] == 'fix them'
    assert result()['files'] == dict(a='b')
    said = capsys.readouterr().err
    assert 'STOPPED: Two mistakes' in said and 'scene 1: is empty. write it' in said


def test_every_failure_is_one_sentence(result, capsys):
    def crash():
        raise ValueError('odd')

    def program():
        raise subprocess.CalledProcessError(1, ['/usr/bin/ffmpeg', '-i'])

    def gone():
        open('/nowhere/at/all')

    for main, text in ((crash, 'ValueError: odd'), (program, 'ffmpeg failed'), (gone, 'Not found')):
        assert ends_with(main) == 1
        assert text in result()['error']
        assert 'Traceback' not in capsys.readouterr().err


@pytest.mark.parametrize('value, code', [(None, 0), (True, 0), (0, 0), (False, 1), (3, 3)])
def test_exit_codes(value, code):
    assert ends_with(lambda: value) == code


def test_a_step_is_done_again_when_a_file_changes(tmp_path):
    f, made = tmp_path / 'in.txt', tmp_path / 'out.txt'
    f.write_text('one')
    made.write_text('x')
    steps = Steps(tmp_path)
    assert steps.needed('a', [f], [made])
    steps.finished('a')
    assert not Steps(tmp_path).needed('a', [f], [made])
    f.write_text('three')
    assert Steps(tmp_path).needed('a', [f], [made])


def test_a_step_that_did_not_finish_is_done_again(tmp_path):
    Steps(tmp_path).needed('a', [1])
    assert Steps(tmp_path).needed('a', [1])


def test_a_damaged_memory_only_costs_time(tmp_path):
    (tmp_path / '.steps.json').write_text('{oops')
    assert Steps(tmp_path).needed('a', [1])


def test_stamp(tmp_path):
    assert 'missing' in stamp(tmp_path / 'no.txt')
    f = tmp_path / 'a.txt'
    f.write_text('1')
    before = stamp(f)
    os.utime(f, (1, 1))
    assert stamp(f) != before and stamp('plain') == 'plain'
