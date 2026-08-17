#!/usr/bin/env python3
"""Validate Sogou PC submission images and summarize SSF mode coverage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from inspect_ssf import inspect_ssf


RULES = {
    "wallpaper_preview": {
        "tokens": ("壁纸预览",), "size": (344, 169), "formats": {"JPEG"}, "max": 600 * 1024,
    },
    "wallpaper": {
        "tokens": ("壁纸图", "壁纸原图"), "size": (1920, 1080), "formats": {"JPEG"}, "max": 7 * 1024 * 1024,
    },
    "list": {
        "tokens": ("列表页",), "size": (420, 210), "formats": {"PNG", "GIF"}, "max": 600 * 1024,
    },
    "banner": {
        "tokens": ("皮肤推广图",), "size": (320, 110), "formats": {"PNG"}, "max": 100_000,
    },
    "square": {
        "tokens": ("推广方形图",), "size": (150, 150), "formats": {"PNG"}, "max": 100_000,
    },
    "detail": {
        "tokens": ("详情页",), "size": (500, 350), "formats": {"PNG", "GIF"}, "max": 600 * 1024,
    },
}


def select_file(files: list[Path], tokens: tuple[str, ...], exclude: tuple[str, ...] = ()) -> Path | None:
    candidates = [
        path for path in files
        if any(token in path.stem for token in tokens)
        and not any(token in path.stem for token in exclude)
    ]
    return sorted(candidates)[0] if candidates else None


def check_image(path: Path, rule: dict[str, object]) -> tuple[dict[str, object], list[str]]:
    errors: list[str] = []
    with Image.open(path) as image:
        frame_count = getattr(image, "n_frames", 1)
        details = {
            "path": str(path.resolve()),
            "size": list(image.size),
            "format": image.format,
            "frames": frame_count,
            "loop": image.info.get("loop"),
            "duration_ms": image.info.get("duration"),
            "bytes": path.stat().st_size,
        }
    if tuple(details["size"]) != rule["size"]:
        errors.append(f"size {details['size']} != {list(rule['size'])}")
    if details["format"] not in rule["formats"]:
        errors.append(f"format {details['format']} not in {sorted(rule['formats'])}")
    if details["bytes"] > rule["max"]:
        errors.append(f"bytes {details['bytes']} > {rule['max']}")
    if details["format"] == "GIF" and frame_count > 1 and details["loop"] != 0:
        errors.append("animated GIF is not configured for infinite loop")
    return details, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission_dir", type=Path)
    parser.add_argument("--ssf", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    directory = args.submission_dir.resolve()
    files = [path for path in directory.iterdir() if path.is_file()]
    errors: list[str] = []
    warnings: list[str] = []
    assets: dict[str, object] = {}

    for role, rule in RULES.items():
        exclude = ("预览",) if role == "wallpaper" else ()
        path = select_file(files, rule["tokens"], exclude)
        if path is None:
            errors.append(f"missing {role}")
            continue
        details, failures = check_image(path, rule)
        assets[role] = details
        errors.extend(f"{role}: {failure}" for failure in failures)

    ssf_path = args.ssf
    if ssf_path is None:
        matches = sorted(directory.glob("*.ssf"))
        ssf_path = matches[0] if matches else None
    ssf_report = inspect_ssf(ssf_path) if ssf_path else None
    if ssf_report is None:
        errors.append("missing SSF")
    else:
        if not ssf_report.get("editor_compatible"):
            errors.append("SSF is not a complete legacy editor project")
        if ssf_report.get("size", 0) > 600 * 1024:
            warnings.append(
                f"SSF is {ssf_report['size']} bytes; verify the current upload form accepts it"
            )
        modes = ssf_report.get("mode_coverage", {})
        dynamic = []
        static = []
        for section, entries in modes.items():
            for entry in entries:
                image = entry.get("image") or {}
                label = f"{section}:{entry.get('key')}={entry.get('resource')}"
                (dynamic if image.get("frames", 1) > 1 else static).append(label)
        ssf_report["dynamic_resources"] = dynamic
        ssf_report["static_resources"] = static

    report = {
        "directory": str(directory),
        "assets": assets,
        "ssf": ssf_report,
        "errors": errors,
        "warnings": warnings,
        "manual_checks_required": [
            "copyright and source permissions",
            "spelling and metadata consistency",
            "logos, URLs, QR codes, watermarks, and third-party marks",
            "strong religious or prohibited imagery",
            "SkinEditor reopen and long-list stretch preview",
            "runtime install, input, controls, scaling, and animation playback",
            "current upload-form limits",
        ],
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(rendered + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
