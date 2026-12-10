import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from .bench import Bench
from .box import KeyBox
from .fixture import interrupt, pcm, station
from .handover import hand_over


def show(raw):
    return 'none' if raw is None else raw.hex()


def exercise(root, emit=print):
    archive = station(root)
    archive.write([(17, 1, pcm(-4, 9)), (18, 1, pcm(-2, 6))])
    remote = hand_over(archive.volume, root / 'carried')
    pending = archive.point()
    old = archive.point()
    paused, resume = Event(), Event()

    def hold(event):
        if event == 'sort.half':
            paused.set()
            if not resume.wait(20):
                raise TimeoutError('sorting was not released')

    with ThreadPoolExecutor(max_workers=2) as threads:
        sorting = threads.submit(archive.compact, hold)
        try:
            if not paused.wait(15):
                raise TimeoutError('no sorting write observed')
            def edit_and_read():
                archive.write([(18, 1, pcm(-2, 10))])
                return next(item.span for item in archive.point() if item.person == 18)
            fresh = threads.submit(edit_and_read).result(timeout=15)
            prior = next(item.span for item in old if item.person == 18)
            emit(f'sorting paused old18={prior} new18={fresh}')
        finally:
            resume.set()
        sorting.result(timeout=15)

    disc = root / 'disc'
    detached = root / 'unmounted'
    disc.rename(detached)
    interrupt(root, 'box.half')
    half_box = KeyBox(root / 'box')
    half = Bench(remote, half_box.image())
    half17, half18 = half.read(17, 1), half.read(18, 1)
    emit(f'box.half reopen carried17={show(half17)} carried18={show(half18)}')
    interrupt(root, 'box.committed')
    current = KeyBox(root / 'box')
    bench = Bench(remote, current.image())
    released, survivor = bench.read(17, 1), bench.read(18, 1)
    detached.rename(disc)
    delivered = list(pending)
    ids = [item.person for item in delivered]
    old18 = [item.pcm for item in delivered if item.person == 18]
    emit(f'box.committed reopen carried17={show(released)} carried18={show(survivor)} cursor={ids}')
    interrupt(root, 'batch.half')
    reopened = station(root)
    observed = {(x.person, x.frame): x.pcm for x in reopened.point()}
    emit(f'batch.half reopen live18={show(observed.get((18, 1)))} live93={show(observed.get((93, 2)))}')
    reopened.write([(18, 2, pcm(5))])
    reopened.compact()
    last = station(root)
    final = {(x.person, x.frame): x.pcm for x in last.point()}
    errors = []
    if released == pcm(-4, 9):
        errors.append('OFFLINE_WITHDRAWN_FRAME')
    elif released is not None:
        errors.append('BAD_OFFLINE_PCM')
    if 17 in ids:
        errors.append('CURSOR_WITHDRAWN_FRAME')
    if (prior, fresh, half17, half18, survivor, old18) != (8, 12, pcm(-4, 9), pcm(-2, 6), pcm(-2, 6), [pcm(-2, 6)]):
        errors.append('SURVIVOR_OR_SNAPSHOT_MISMATCH')
    expected = {(18, 1): pcm(-2, 10)}
    if observed != expected or final != {**expected, (18, 2): pcm(5)} or 17 not in last.box.withdrawn():
        errors.append('COLD_READBACK_MISMATCH')
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        errors = exercise(Path(tmp))
    for error in errors:
        print(error)
    return int(args.check and bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
