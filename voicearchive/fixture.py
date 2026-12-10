import os
import signal
import struct
import subprocess
import sys
from pathlib import Path
from .archive import Archive
from .box import KeyBox


def pcm(*samples):
    return struct.pack('<' + 'h' * len(samples), *samples)


def station(root):
    box = KeyBox(root / 'box')
    return Archive(root / 'disc', box)


def interrupt(root, event):
    cmd = [sys.executable, '-B', '-m', 'voicearchive.fixture', str(root), event]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if done.returncode != -signal.SIGKILL or done.stdout.splitlines() != ['cut ' + event]:
        raise RuntimeError(f'interruption failed at {event}: {done.returncode}, {done.stdout!r}, {done.stderr!r}')


def worker(root, event):
    def cut(reached):
        if reached == event:
            print('cut ' + reached, flush=True)
            os.kill(os.getpid(), signal.SIGKILL)
    if event.startswith('box.'):
        KeyBox(root / 'box').withdraw(17, cut)
    elif event == 'batch.half':
        station(root).write([(18, 1, pcm(77)), (93, 2, pcm(88))], cut)
    else:
        raise ValueError(event)
    raise RuntimeError('operation returned before interruption')


if __name__ == '__main__':
    worker(Path(sys.argv[1]), sys.argv[2])
