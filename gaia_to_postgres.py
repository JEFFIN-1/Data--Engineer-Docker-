from pathlib import Path
import subprocess
import sys


def main() -> int:
    script = Path(__file__).resolve().parent / "pipeline" / "ingest_stars.py"
    cmd = [sys.executable, str(script), *sys.argv[1:]]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
