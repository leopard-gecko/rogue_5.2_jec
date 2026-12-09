#!/usr/bin/env python3
"""Generate the existing rogue52.rb Formula from the actual Release tar.gz.

The template mirrors homebrew-game/rogue52.rb; the resulting Formula is an
Actions artifact and must be reviewed and published separately.
"""
import argparse
import hashlib
from pathlib import Path
import re

REPO = "leopard-gecko/rogue_5.2_jec"
FORMULAS = ("rogue52.rb",)
TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "homebrew" / "templates"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Exact release tag, e.g. v007")
    parser.add_argument("--source", required=True, type=Path,
                        help="Original source tar.gz from this Actions run")
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if not re.fullmatch(r"v[0-9]{3}", args.tag, flags=re.ASCII):
        parser.error("tag must be v followed by exactly three digits")
    release_number = args.tag[1:]
    expected_name = f"rogue52_{release_number}-src.tar.gz"
    if args.source.name != expected_name:
        parser.error(f"source archive must be {expected_name}, got {args.source.name}")
    if not args.source.is_file() or args.source.stat().st_size == 0:
        parser.error("source archive is missing or empty")

    sha = hashlib.sha256()
    with args.source.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(chunk)
    source_sha256 = sha.hexdigest()
    version = f"5.2.{release_number}"
    url = f"https://github.com/{REPO}/releases/download/{args.tag}/{expected_name}"

    values = {
        "@SOURCE_URL@": url,
        "@VERSION@": version,
        "@SHA256@": source_sha256,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for filename in FORMULAS:
        template = (TEMPLATE_DIR / f"{filename}.in").read_text(encoding="utf-8")
        for placeholder, value in values.items():
            if template.count(placeholder) != 1:
                raise ValueError(f"{filename}: expected exactly one {placeholder}")
            template = template.replace(placeholder, value)
        if re.search(r"@[A-Z_]+@", template):
            raise ValueError(f"{filename}: unresolved placeholder")
        (args.output_dir / filename).write_text(template, encoding="utf-8")
        print(f"Generated {args.output_dir / filename}")

    print(f"Source SHA-256: {source_sha256}")
    print(f"Formula source URL: {url}")
    print("Publish the draft Release before updating homebrew-game.")


if __name__ == "__main__":
    main()
