from pathlib import Path
import shutil


def hand_over(volume, destination):
    destination = Path(destination)
    destination.mkdir()
    try:
        with volume.gate:
            for source in (volume.run.path, volume.log.path):
                if source.exists():
                    shutil.copyfile(source, destination / source.name)
    except Exception:
        shutil.rmtree(destination)
        raise
    return destination
