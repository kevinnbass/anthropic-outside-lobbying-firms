#!/usr/bin/env python3
"""Make the numbers, the card and the page of this folder again and compare each with this folder's file.

    python3 -IB build/redraw.py [--out NEW_FOLDER]"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import claim

FOLDER = HERE.parent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("changed file: " + name)
    settings = json.loads((HERE / "claim.json").read_text(encoding="utf-8"))
    tables = {n: (FOLDER / f"tables/{n}.tsv").read_bytes() for n in settings["page"]["tables"]}
    pictures = {p.name: p.read_bytes() for p in sorted((FOLDER / "page").glob("*"))}
    made, wrong = claim.outputs(settings, tables, pictures, HERE / "fonts"), []
    for name, data in sorted(made.items()):
        same = (FOLDER / name).read_bytes() == data
        print("SAME " if same else "OTHER", name)
        wrong += [] if same else [name]
    if a.out:
        if a.out.resolve().is_relative_to(FOLDER):
            raise SystemExit("use a new folder outside this one")
        for name, data in made.items():
            (a.out / name).parent.mkdir(parents=True, exist_ok=True)
            (a.out / name).write_bytes(data)
    if wrong:
        raise SystemExit("redraw: DIFFERENT " + ", ".join(wrong))
    print("redraw: PASS")


if __name__ == "__main__":
    main()
