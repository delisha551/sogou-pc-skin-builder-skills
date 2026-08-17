#!/usr/bin/env python3
"""Classify Sogou SSF files and validate legacy ZIP editor projects."""

from __future__ import annotations

import argparse
import io
import json
import re
import zipfile
from pathlib import Path

from PIL import Image


ASSET_PATTERN = re.compile(r"([^\s,=]+?\.(?:bmp|gif|jpe?g|png|apng|swf|ssw))", re.I)
SCHEME_RESOURCE_KEYS = {
    "Scheme_H1": ("pic",),
    "Scheme_H2": ("pinyin_pic", "zhongwen_pic"),
    "Scheme_V1": ("pic",),
    "Scheme_V2": ("pinyin_pic", "zhongwen_pic"),
    "StatusBar": ("pic",),
}


def decode_ini(data: bytes) -> tuple[str, str]:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16"), "utf-16"
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1"), "latin-1"


def parse_ini(text: str) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    current = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            result.setdefault(current, {})
        elif "=" in line:
            key, value = line.split("=", 1)
            result.setdefault(current, {})[key.strip()] = value.strip()
    return result


def image_info(data: bytes) -> dict[str, object] | None:
    try:
        with Image.open(io.BytesIO(data)) as image:
            durations = []
            for index in range(getattr(image, "n_frames", 1)):
                image.seek(index)
                durations.append(int(image.info.get("duration", 0)))
            return {
                "format": image.format,
                "size": list(image.size),
                "mode": image.mode,
                "frames": getattr(image, "n_frames", 1),
                "duration_total_ms": sum(durations),
                "loop": image.info.get("loop"),
            }
    except Exception:
        return None


def inspect_ssf(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    report: dict[str, object] = {
        "path": str(path.resolve()),
        "size": len(data),
        "header_hex": data[:16].hex(" "),
    }

    if data.startswith(b"Skin") and len(data) >= 8:
        version = int.from_bytes(data[4:8], "little")
        report.update(
            format=f"skin-container-v{version}",
            container_version=version,
            editor_compatible=False,
            reason="Published Skin container; legacy SkinEditor expects a ZIP project.",
        )
        return report

    if not zipfile.is_zipfile(path):
        report.update(format="unknown", editor_compatible=False)
        return report

    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        root_names = [name for name in names if "/" not in name.rstrip("/")]
        by_lower = {name.lower(): name for name in root_names}
        ini_name = by_lower.get("skin.ini")
        missing: list[str] = []
        resources: dict[str, object] = {}
        metadata: dict[str, str] = {}
        mode_coverage: dict[str, list[dict[str, object]]] = {}

        if ini_name:
            ini_text, ini_encoding = decode_ini(archive.read(ini_name))
            parsed = parse_ini(ini_text)
            metadata = {
                key: parsed.get("General", {}).get(key, "")
                for key in ("skin_name", "skin_version", "skin_author", "skin_time", "skin_info")
            }
            referenced = sorted({m.group(1) for m in ASSET_PATTERN.finditer(ini_text)})
            missing = [name for name in referenced if name.lower() not in by_lower]
            for section, keys in SCHEME_RESOURCE_KEYS.items():
                entries = []
                values = parsed.get(section, {})
                for key in keys:
                    resource = values.get(key)
                    if not resource:
                        continue
                    actual = by_lower.get(resource.lower())
                    info = image_info(archive.read(actual)) if actual else None
                    entries.append({"key": key, "resource": resource, "image": info})
                mode_coverage[section] = entries
        else:
            ini_encoding = None

        for name in root_names:
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp", ".apng")):
                info = image_info(archive.read(name))
                if info:
                    resources[name] = info

        report.update(
            format="legacy-zip-project",
            editor_compatible=bool(ini_name and not missing),
            entry_count=len(names),
            root_ini=ini_name,
            ini_encoding=ini_encoding,
            missing_referenced_assets=missing,
            metadata=metadata,
            mode_coverage=mode_coverage,
            resources=resources,
        )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    reports = [inspect_ssf(path) for path in args.paths]
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0 if all(r.get("editor_compatible") for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
