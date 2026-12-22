"""Run the benchmark end to end with the active Python interpreter."""
import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run(*arguments):
    subprocess.run([sys.executable, *arguments], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split-indices", type=Path)
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = str(Path("runs") / stamp)
    archive = ["--split-indices", str(args.split_indices)] if args.split_indices else []
    run("main.py", "fetch-data")
    run("-m", "unittest", "discover", "-s", "tests", "-v")
    run("main.py", "run", "--output", output, *archive)
    run("report.py", output)
    run("audit.py", output)
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
