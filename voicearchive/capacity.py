from pathlib import Path

BOX_BYTES = 4096
DISC_BYTES = 64 * 1024 * 1024


def used(directory):
    return sum(path.stat().st_size for path in Path(directory).rglob('*') if path.is_file())


def check(directory, extra, limit):
    if used(directory) + extra > limit:
        raise OSError('medium full')
