#!/usr/bin/env python3
"""Validate local-only Sogou skin production assets without store-submission rules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from inspect_ssf import inspect_ssf


IMAGE_SPECS = {
    "h1_design": ((530, 148), ("横排合窗口",)),
    "v1_design": ((254, 377), ("竖排",)),
    "status_design": ((302, 300), ("状态栏",)),
    "h2_pinyin": ((200, 30), ("横排分窗口", "拼音")),
    "h2_candidate": ((200, 30), ("横排分窗口", "候选")),
    "v2_pinyin": ((200, 30), ("竖排分窗口", "拼音")),
    "v2_candidate": ((200, 120), ("竖排分窗口", "候选")),
}
ICON_NAMES = {"A-1.png", "pifu-1.png", "shezhi-1.png", "ying-1.png", "zhong-1.png"}


def find_named_image(root: Path, tokens: tuple[str, ...]) -> Path | None:
    for path in root.rglob("*.png"):
        if all(token in path.name for token in tokens) and "预览" not in path.name and "检查" not in path.name:
            if tokens == ("竖排",) and "分窗口" in path.name:
                continue
            return path
    return None


def read_size(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        return image.size


def image_info(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        pixels = rgba.load(); dirty = 0
        for y in range(rgba.height):
            for x in range(rgba.width):
                red, green, blue, alpha = pixels[x, y]
                if alpha == 0 and (red or green or blue):
                    dirty += 1
        return {
            "path": str(path),
            "size": list(image.size),
            "mode": image.mode,
            "alpha_extrema": list(rgba.getchannel("A").getextrema()),
            "transparent_rgb_dirty_pixels": dirty,
        }


def gif_info(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        durations = []
        for index in range(getattr(image, "n_frames", 1)):
            image.seek(index)
            durations.append(image.info.get("duration", 0))
        return {
            "path": str(path),
            "size": list(image.size),
            "frames": getattr(image, "n_frames", 1),
            "durations_ms": durations,
            "duration_total_ms": sum(durations),
            "loop": image.info.get("loop"),
        }


def ssf_has_dynamic_modes(report: dict[str, object]) -> bool:
    coverage = report.get("mode_coverage", {})
    if not isinstance(coverage, dict):
        return False
    for entries in coverage.values():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            image = entry.get("image")
            if isinstance(image, dict) and (image.get("frames", 1) > 1 or image.get("format") in {"GIF", "APNG"}):
                return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    root = args.directory.resolve()
    missing: list[str] = []
    warnings: list[str] = []
    assets: dict[str, object] = {}

    for key, (expected, tokens) in IMAGE_SPECS.items():
        path = find_named_image(root, tokens)
        if not path:
            missing.append(f"missing {key} PNG")
            continue
        info = image_info(path); assets[key] = info
        if tuple(info["size"]) != expected:  # type: ignore[arg-type]
            missing.append(f"{key}: size {info['size']} != {list(expected)}")
        if info["alpha_extrema"] == [255, 255]:
            warnings.append(f"{key}: no transparent pixels detected")
        if info["transparent_rgb_dirty_pixels"]:
            warnings.append(f"{key}: {info['transparent_rgb_dirty_pixels']} fully transparent pixels retain nonzero RGB; sanitize before GIF encoding")

    icon_paths = {path.name: path for path in root.rglob("*.png") if path.name in ICON_NAMES}
    missing_icons = sorted(ICON_NAMES - set(icon_paths))
    if missing_icons:
        missing.append(f"missing simplified icons: {missing_icons}")
    for name, path in sorted(icon_paths.items()):
        info = image_info(path)
        if info["size"] != [30, 30] or info["alpha_extrema"] == [255, 255]:
            missing.append(f"{name}: expected 30x30 with transparency")
    assets["simplified_icons"] = sorted(str(path) for path in icon_paths.values())

    ssf_paths = sorted(root.glob("*.ssf"))
    ssf_reports = [inspect_ssf(path) for path in ssf_paths]
    assets["ssf"] = ssf_reports
    if not ssf_reports:
        missing.append("missing root SSF")
    valid_ssf = [report for report in ssf_reports if report.get("editor_compatible") and not report.get("missing_referenced_assets")]
    pure_static_ssf = [report for report in valid_ssf if not ssf_has_dynamic_modes(report)]
    dynamic_ssf = [report for report in valid_ssf if ssf_has_dynamic_modes(report)]

    gifs = []
    for path in root.rglob("*.gif"):
        info = gif_info(path); gifs.append(info)
    assets["gifs"] = gifs
    h1_gifs = [info for info in gifs if info["size"] == [600, 171] and info["frames"] == 15]
    status_gifs = [info for info in gifs if info["size"] == [218, 200] and info["frames"] == 14]

    outline_h1 = list(root.rglob("frame-*-outline.png"))
    outline_600 = [path for path in outline_h1 if read_size(path) == (600, 171)]
    outline_218 = [path for path in outline_h1 if read_size(path) == (218, 200)]
    assets["outline_frame_counts"] = {"h1": len(outline_600), "status": len(outline_218)}
    if h1_gifs and len(outline_600) != 15:
        warnings.append(f"H1 outline frame count {len(outline_600)} != 15")
    if status_gifs and len(outline_218) != 14:
        warnings.append(f"status outline frame count {len(outline_218)} != 14")

    merged_dirs = [path for path in root.rglob("*") if path.is_dir() and "merged" in path.name.lower()]
    merged_frames = [path for directory in merged_dirs for path in directory.glob("*.png")]
    manifests = list(root.rglob("*manifest*.csv")) + list(root.rglob("*时间*.csv"))

    static_design_complete = not any(item for item in missing if item.startswith("missing ") or "size" in item or "expected 30x30" in item)
    levels = {
        "static_design_assets_complete": static_design_complete,
        "pure_static_install_ready": static_design_complete and bool(pure_static_ssf),
        "mixed_dynamic_install_ready": static_design_complete and bool(dynamic_ssf) and bool(h1_gifs) and bool(status_gifs),
        "dynamic_rebuildable": static_design_complete and bool(dynamic_ssf) and len(merged_frames) >= 29 and bool(manifests),
    }
    if static_design_complete and not pure_static_ssf:
        warnings.append("no pure-static SSF; inspected SSF uses dynamic H1/status resources")
    if levels["mixed_dynamic_install_ready"] and not levels["dynamic_rebuildable"]:
        warnings.append("dynamic kit is install-ready but not rebuildable: merged RGBA frames or timing manifest missing")
    position_notes = [path for path in root.rglob("*") if path.is_file() and "位置" in path.name and path.suffix.lower() in {".md", ".txt"}]
    if not position_notes:
        warnings.append("missing standalone SkinEditor image-position and text-adjustment handoff")

    report = {
        "directory": str(root),
        "profile": "local-reference",
        "levels": levels,
        "assets": assets,
        "missing": missing,
        "warnings": warnings,
        "submission_assets_checked": False,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if levels["pure_static_install_ready"] or levels["mixed_dynamic_install_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
