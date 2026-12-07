"""Atomic writes that wait for free disk space (/home is shared with a heavy writer)."""
import os, shutil, sys, time

MIN_FREE = 300 * 1024 * 1024


def wait_space(path, need=0):
    d = os.path.dirname(os.path.abspath(path))
    while shutil.disk_usage(d).free < MIN_FREE + need:
        print(f"  low disk on {d} ({shutil.disk_usage(d).free >> 20} MB free), pausing 60s", file=sys.stderr, flush=True)
        time.sleep(60)


def atomic_write(path, data, mode="w"):
    """data: str (mode 'w') or bytes (mode 'wb'). Temp file + fsync + rename; retries on ENOSPC."""
    while True:
        wait_space(path, len(data) if isinstance(data, (bytes, bytearray)) else len(data.encode()))
        tmp = path + ".tmp"
        try:
            with open(tmp, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
            return
        except OSError as e:
            try:
                os.remove(tmp)
            except OSError:
                pass
            if e.errno != 28:
                raise
            print("  ENOSPC, retrying in 60s", file=sys.stderr, flush=True)
            time.sleep(60)
