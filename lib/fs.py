import os


def exists(path):
    try:
        os.stat(path)
        return True
    except OSError:
        return False


def ensure(path):
    parts = path.split("/")
    current = ""
    for part in parts:
        if not part:
            continue
        current += "/" + part
        try:
            os.mkdir(current)
        except OSError:
            pass


def list_files(path, suffix=""):
    try:
        return sorted(name for name in os.listdir(path)
                      if not suffix or name.lower().endswith(suffix.lower()))
    except OSError:
        return []
