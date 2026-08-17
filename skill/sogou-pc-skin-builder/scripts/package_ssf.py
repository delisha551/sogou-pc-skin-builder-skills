#!/usr/bin/env python3
"""Copy and patch a legacy ZIP SSF while preserving the source template."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

from inspect_ssf import decode_ini, inspect_ssf


def parse_mapping(value: str) -> tuple[str, str]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("expected NAME=VALUE")
    return tuple(value.split("=", 1))  # type: ignore[return-value]


def encode_ini(text: str, encoding: str) -> bytes:
    if encoding == "utf-16":
        return text.encode("utf-16")
    return text.encode(encoding)


def patch_ini(text: str, section: str, key: str, value: str) -> str:
    section_pattern = re.compile(
        rf"(?ms)(^\[{re.escape(section)}\]\r?\n)(.*?)(?=^\[|\Z)"
    )
    match = section_pattern.search(text)
    if not match:
        raise ValueError(f"missing INI section: {section}")
    body = match.group(2)
    key_pattern = re.compile(rf"(?mi)^{re.escape(key)}=.*$")
    replacement = f"{key}={value}"
    if key_pattern.search(body):
        body = key_pattern.sub(replacement, body, count=1)
    else:
        newline = "\r\n" if "\r\n" in text else "\n"
        body = body.rstrip("\r\n") + newline + replacement + newline + newline
    return text[: match.start(2)] + body + text[match.end(2) :]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replace", action="append", default=[], type=parse_mapping,
                        metavar="ENTRY=PATH")
    parser.add_argument("--set", dest="sets", action="append", default=[], type=parse_mapping,
                        metavar="SECTION.KEY=VALUE")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    template = args.template.resolve()
    output = args.output.resolve()
    if template == output:
        raise ValueError("output must differ from template")
    if output.exists() and not args.force and not args.dry_run:
        raise FileExistsError(f"refusing to overwrite {output}; pass --force explicitly")
    if not zipfile.is_zipfile(template):
        raise ValueError("template is not a legacy ZIP SSF")

    replacements = {entry: Path(source).read_bytes() for entry, source in args.replace}
    with zipfile.ZipFile(template) as source_zip:
        infos = source_zip.infolist()
        entries = {info.filename: source_zip.read(info.filename) for info in infos}
    by_lower = {name.lower(): name for name in entries}
    ini_name = by_lower.get("skin.ini")
    if not ini_name:
        raise ValueError("template has no root skin.ini")

    ini_text, encoding = decode_ini(entries[ini_name])
    for target, value in args.sets:
        if "." not in target:
            raise ValueError(f"INI target must be SECTION.KEY: {target}")
        section, key = target.rsplit(".", 1)
        ini_text = patch_ini(ini_text, section, key, value)
    entries[ini_name] = encode_ini(ini_text, encoding)

    normalized: dict[str, bytes] = {}
    for requested, data in replacements.items():
        actual = by_lower.get(requested.lower(), requested)
        normalized[actual] = data
        entries[actual] = data

    print(f"template={template}")
    print(f"output={output}")
    print(f"replacements={sorted(normalized)}")
    print(f"ini_patches={len(args.sets)}")
    if args.dry_run:
        print("dry_run=true")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    existing = {info.filename for info in infos}
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as target_zip:
        for info in infos:
            target_zip.writestr(info, entries[info.filename])
        for name in sorted(set(entries) - existing):
            target_zip.writestr(name, entries[name])

    report = inspect_ssf(output)
    if not report.get("editor_compatible"):
        output.unlink(missing_ok=True)
        raise RuntimeError(f"patched SSF failed structural validation: {report}")
    print(f"size={output.stat().st_size}")
    print("editor_compatible=true")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
