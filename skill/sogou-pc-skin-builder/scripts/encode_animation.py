#!/usr/bin/env python3
"""Validate ordered RGBA frames and encode transparent GIF/APNG animations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def parse_size(value: str) -> tuple[int, int]:
    try:
        width, height = value.lower().split("x", 1)
        size = (int(width), int(height))
    except Exception as error:
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT") from error
    if min(size) < 1:
        raise argparse.ArgumentTypeError("size values must be positive")
    return size


def premultiplied_resize(frame: Image.Image, size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    rgba = np.asarray(frame.convert("RGBA"), dtype=np.float32)
    alpha = rgba[..., 3] / 255.0
    premultiplied = rgba[..., :3] * alpha[..., None]
    channels = [
        np.asarray(Image.fromarray(premultiplied[..., index], "F").resize(size, Image.Resampling.LANCZOS))
        for index in range(3)
    ]
    resized_alpha = np.asarray(
        Image.fromarray(alpha * 255.0, "F").resize(size, Image.Resampling.LANCZOS),
        dtype=np.float32,
    )
    alpha_fraction = np.clip(resized_alpha, 0, 255)[..., None] / 255.0
    rgb = np.divide(
        np.stack(channels, axis=-1), alpha_fraction,
        out=np.zeros((*resized_alpha.shape, 3), dtype=np.float32),
        where=alpha_fraction > 1 / 255,
    )
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8), np.clip(resized_alpha, 0, 255)


def make_palette(rgb_frames: list[np.ndarray], masks: list[np.ndarray], colors: int) -> list[int]:
    samples = [rgb[mask] for rgb, mask in zip(rgb_frames, masks) if np.any(mask)]
    if not samples:
        raise ValueError("all frames are fully transparent")
    pixels = np.concatenate(samples)
    if len(pixels) > 300_000:
        pixels = pixels[:: max(1, len(pixels) // 300_000)][:300_000]
    strip = Image.fromarray(pixels.reshape(1, -1, 3), "RGB")
    quantized = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    palette = (quantized.getpalette() or [])[: colors * 3]
    palette.extend([0] * (255 * 3 - len(palette)))
    palette.extend([0, 0, 0])
    return palette


def nearest_indices(rgb: np.ndarray, palette: list[int]) -> np.ndarray:
    colors = np.asarray(palette[:255 * 3], dtype=np.int16).reshape(255, 3)
    unique, inverse = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True)
    distances = np.sum(
        (unique[:, None].astype(np.int32) - colors[None].astype(np.int32)) ** 2,
        axis=2,
    )
    return np.argmin(distances, axis=1).astype(np.uint8)[inverse].reshape(rgb.shape[:2])


def palette_frame(rgb: np.ndarray, opaque: np.ndarray, palette: list[int]) -> Image.Image:
    palette_image = Image.new("P", (1, 1))
    palette_image.putpalette(palette)
    quantized = Image.fromarray(rgb, "RGB").quantize(
        palette=palette_image, dither=Image.Dither.NONE
    )
    indices = np.asarray(quantized, dtype=np.uint8).copy()
    bad = opaque & (indices == 255)
    if np.any(bad):
        indices[bad] = nearest_indices(rgb[bad].reshape(-1, 1, 3), palette).reshape(-1)
    indices[~opaque] = 255
    result = Image.fromarray(indices, "P")
    result.putpalette(palette)
    result.info["transparency"] = 255
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frame_dir", type=Path)
    parser.add_argument("--pattern", default="*.png")
    parser.add_argument("--gif", type=Path)
    parser.add_argument("--apng", type=Path)
    parser.add_argument("--duration-ms", type=int, default=167)
    parser.add_argument("--size", type=parse_size)
    parser.add_argument("--colors", type=int, default=255)
    parser.add_argument("--alpha-threshold", type=int, default=128)
    parser.add_argument("--expected-frames", type=int)
    parser.add_argument("--max-bytes", type=int)
    args = parser.parse_args()

    if not args.gif and not args.apng:
        parser.error("at least one of --gif or --apng is required")
    if not 2 <= args.colors <= 255:
        parser.error("--colors must be in 2..255")
    if not 0 <= args.alpha_threshold <= 255:
        parser.error("--alpha-threshold must be in 0..255")

    paths = sorted(args.frame_dir.glob(args.pattern))
    if not paths:
        raise FileNotFoundError(f"no frames match {args.pattern!r} in {args.frame_dir}")
    if args.expected_frames is not None and len(paths) != args.expected_frames:
        raise ValueError(f"frame count {len(paths)} != expected {args.expected_frames}")

    frames: list[Image.Image] = []
    source_size = None
    for path in paths:
        with Image.open(path) as image:
            if image.mode != "RGBA":
                raise ValueError(f"frame is not RGBA: {path}")
            if source_size is None:
                source_size = image.size
            elif image.size != source_size:
                raise ValueError(f"frame size mismatch: {path} {image.size} != {source_size}")
            frames.append(image.copy())

    target_size = args.size or source_size
    assert target_size is not None
    rgb_frames: list[np.ndarray] = []
    alpha_frames: list[np.ndarray] = []
    resized_frames: list[Image.Image] = []
    for frame in frames:
        rgb, alpha = premultiplied_resize(frame, target_size)
        rgb_frames.append(rgb)
        alpha_frames.append(alpha)
        resized_frames.append(
            Image.fromarray(np.dstack([rgb, np.rint(alpha).astype(np.uint8)]), "RGBA")
        )

    outputs: dict[str, object] = {}
    if args.apng:
        args.apng.parent.mkdir(parents=True, exist_ok=True)
        resized_frames[0].save(
            args.apng, save_all=True, append_images=resized_frames[1:],
            duration=args.duration_ms, loop=0, disposal=2, blend=0, optimize=True,
        )
        outputs["apng"] = {"path": str(args.apng.resolve()), "bytes": args.apng.stat().st_size}

    if args.gif:
        masks = [alpha >= args.alpha_threshold for alpha in alpha_frames]
        palette = make_palette(rgb_frames, masks, args.colors)
        encoded = [palette_frame(rgb, mask, palette) for rgb, mask in zip(rgb_frames, masks)]
        gif_duration = max(10, round(args.duration_ms / 10) * 10)
        args.gif.parent.mkdir(parents=True, exist_ok=True)
        encoded[0].save(
            args.gif, save_all=True, append_images=encoded[1:], duration=gif_duration,
            loop=0, transparency=255, disposal=2, optimize=False,
        )
        size = args.gif.stat().st_size
        if args.max_bytes is not None and size > args.max_bytes:
            raise RuntimeError(f"GIF is {size} bytes, above limit {args.max_bytes}")
        outputs["gif"] = {
            "path": str(args.gif.resolve()), "bytes": size, "duration_ms": gif_duration
        }

    report = {
        "frames": len(frames),
        "source_size": list(source_size),
        "target_size": list(target_size),
        "first": paths[0].name,
        "last": paths[-1].name,
        "outputs": outputs,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
