import argparse
import sys
from pathlib import Path

from scrooge.processors.mt940 import MT940Processor


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("-d", "--directory", type=str)

    parser.add_argument("file", type=str, nargs=argparse.REMAINDER)

    args = parser.parse_args()

    files = []

    if args.file:
        files.extend([Path(f) for f in args.file])

    if args.directory:
        files.extend(Path(args.directory).glob('*'))

    for fn in files:
        with fn.open() as f:
            parsed = MT940Processor().parse(f)
            print(parsed.model_dump_json())

    if len(sys.argv) < 2:
            f = sys.stdin.read()
            parsed = MT940Processor().parse(f)
            print(parsed.model_dump_json())

if __name__ == "__main__":
    main()
