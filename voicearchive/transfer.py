import os


def quiet(event):
    pass


def sync(file):
    file.flush()
    os.fsync(file.fileno())


def transfer(file, data, event, hook):
    split = len(data) // 2
    file.write(data[:split])
    sync(file)
    hook(event + '.half')
    file.write(data[split:])
    sync(file)
