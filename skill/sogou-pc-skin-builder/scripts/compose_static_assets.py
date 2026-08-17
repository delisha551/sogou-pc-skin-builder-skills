#!/usr/bin/env python3
"""Compose static SkinEditor assets from accepted background and character masters."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


RESAMPLE = Image.Resampling.LANCZOS
ALIASES = {
    "horizontal_bg": ("bg-horizontal-master.png", "P0-01-bg-horizontal-master.png"),
    "vertical_bg": ("bg-vertical-master.png", "P0-02-bg-vertical-master.png"),
    "idle_bg": ("bg-idle-master.png", "P0-03-bg-idle-master.png"),
    "idle_open": ("character-idle-open.png", "P0-04-character-idle-open.png"),
    "idle_closed": ("character-idle-closed.png", "P0-04-character-idle-closed.png"),
    "left_open": ("character-left-open.png", "P0-05-character-left-avatar-open.png"),
    "left_closed": ("character-left-closed.png", "P0-05-character-left-avatar-closed.png"),
    "right_open": ("character-right-open.png", "P0-06-character-right-open.png"),
    "right_closed": ("character-right-closed.png", "P0-06-character-right-closed.png"),
    "vertical_open": ("character-vertical-open.png", "P1-01-character-vertical-open.png"),
    "vertical_closed": ("character-vertical-closed.png", "P1-01-character-vertical-closed.png"),
}
CLASSIC_OUTPUT_SPECS = {
    "H1-main.png": (620, 148), "H1-main-closed.png": (620, 148), "H1-mask.png": (620, 148),
    "H2-pinyin.png": (520, 44), "H2-pinyin-mask.png": (520, 44),
    "H2-candidate.png": (620, 104), "H2-candidate-closed.png": (620, 104),
    "H2-candidate-mask.png": (620, 104),
    "V1-main.png": (310, 280), "V1-main-closed.png": (310, 280), "V1-mask.png": (310, 280),
    "V2-pinyin.png": (310, 44), "V2-pinyin-mask.png": (310, 44),
    "V2-candidate.png": (310, 236), "V2-candidate-closed.png": (310, 236),
    "V2-candidate-mask.png": (310, 236),
    "StatusBar-main.png": (210, 42), "StatusBar-mask.png": (210, 42),
    "Idle-open.png": (150, 134), "Idle-closed.png": (150, 134), "Idle-mask.png": (150, 134),
}
COMPACT_MASCOT_OUTPUT_SPECS = {
    **CLASSIC_OUTPUT_SPECS,
    "H2-candidate.png": (520, 44), "H2-candidate-closed.png": (520, 44),
    "H2-candidate-mask.png": (520, 44),
    "V2-candidate.png": (310, 72), "V2-candidate-closed.png": (310, 72),
    "V2-candidate-mask.png": (310, 72),
    "StatusBar-main.png": (218, 200), "StatusBar-mask.png": (218, 200),
}
LOCAL_REFERENCE_OUTPUT_SPECS = {
    **CLASSIC_OUTPUT_SPECS,
    "H1-main.png": (530, 148), "H1-main-closed.png": (530, 148),
    "H1-mask.png": (530, 148),
    "H2-pinyin.png": (200, 30), "H2-pinyin-mask.png": (200, 30),
    "H2-candidate.png": (200, 30), "H2-candidate-closed.png": (200, 30),
    "H2-candidate-mask.png": (200, 30),
    "V1-main.png": (254, 377), "V1-main-closed.png": (254, 377),
    "V1-mask.png": (254, 377),
    "V2-pinyin.png": (200, 30), "V2-pinyin-mask.png": (200, 30),
    "V2-candidate.png": (200, 120), "V2-candidate-closed.png": (200, 120),
    "V2-candidate-mask.png": (200, 120),
    "StatusBar-main.png": (302, 300), "StatusBar-mask.png": (302, 300),
}
OUTPUT_SPECS_BY_PROFILE = {
    "classic": CLASSIC_OUTPUT_SPECS,
    "compact-mascot": COMPACT_MASCOT_OUTPUT_SPECS,
    "local-reference": LOCAL_REFERENCE_OUTPUT_SPECS,
}


def find_source(directory: Path, names: tuple[str, ...]) -> Path:
    for name in names:
        path = directory / name
        if path.is_file():
            return path
    raise FileNotFoundError(f"missing source; expected one of: {', '.join(names)}")


def load_sources(directory: Path) -> dict[str, Image.Image]:
    return {
        key: Image.open(find_source(directory, aliases)).convert("RGBA")
        for key, aliases in ALIASES.items()
    }


def cover_crop(image: Image.Image, size: tuple[int, int], anchor=(0.5, 0.5)) -> Image.Image:
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), RESAMPLE)
    left = round(max(0, resized.width - size[0]) * anchor[0])
    top = round(max(0, resized.height - size[1]) * anchor[1])
    return resized.crop((left, top, left + size[0], top + size[1]))


def mask(size: tuple[int, int], radius: int) -> Image.Image:
    scale = 4
    large = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    ImageDraw.Draw(large).rounded_rectangle(
        (0, 0, large.width - 1, large.height - 1), radius=radius * scale, fill=255
    )
    gray = large.resize(size, RESAMPLE)
    return Image.merge("RGBA", (gray, gray, gray, Image.new("L", size, 255)))


def apply_mask(image: Image.Image, matte: Image.Image) -> Image.Image:
    result = image.convert("RGBA").copy()
    result.putalpha(matte.convert("L"))
    return result


def mask_from_alpha(image: Image.Image) -> Image.Image:
    alpha = image.convert("RGBA").getchannel("A")
    return Image.merge("RGBA", (alpha, alpha, alpha, Image.new("L", image.size, 255)))


def glass_panel(background: Image.Image, size: tuple[int, int], radius: int,
                anchor=(0.5, 0.5)) -> Image.Image:
    matte = mask(size, radius)
    panel = apply_mask(cover_crop(background, size, anchor), matte)
    wash = Image.new("RGBA", size, (247, 251, 255, 116))
    panel = Image.alpha_composite(panel, wash)
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), radius=radius,
                           outline=(69, 123, 229, 210), width=2)
    draw.rounded_rectangle((3, 3, size[0] - 4, size[1] - 4), radius=max(2, radius - 2),
                           outline=(255, 255, 255, 190), width=1)
    return panel


def subject_pair(opened: Image.Image, closed: Image.Image, height: int) -> tuple[Image.Image, Image.Image]:
    bounds = opened.getchannel("A").getbbox()
    if not bounds:
        raise ValueError("character source is fully transparent")
    open_crop = opened.crop(bounds)
    closed_crop = closed.crop(bounds)
    size = (max(1, round(open_crop.width * height / open_crop.height)), height)
    return open_crop.resize(size, RESAMPLE), closed_crop.resize(size, RESAMPLE)


def paste_pair(open_base: Image.Image, closed_base: Image.Image,
               pair: tuple[Image.Image, Image.Image], xy: tuple[int, int]) -> None:
    open_base.alpha_composite(pair[0], xy)
    closed_base.alpha_composite(pair[1], xy)


def save_pair(opened: Image.Image, closed: Image.Image, matte: Image.Image, output: Path,
              names: tuple[str, str, str]) -> None:
    apply_mask(opened, matte).save(output / names[0], optimize=True)
    apply_mask(closed, matte).save(output / names[1], optimize=True)
    matte.save(output / names[2], optimize=True)


def build_modes(source: dict[str, Image.Image], output: Path,
                layout_profile: str = "classic") -> None:
    if layout_profile not in OUTPUT_SPECS_BY_PROFILE:
        raise ValueError(f"unknown layout profile: {layout_profile}")
    horizontal = source["horizontal_bg"]
    if layout_profile == "compact-mascot":
        h1o = Image.new("RGBA", (620, 148), (0, 0, 0, 0)); h1c = h1o.copy()
        panel = glass_panel(horizontal, (520, 70), 12, (0.5, 0.48))
        h1o.alpha_composite(panel, (50, 48)); h1c.alpha_composite(panel, (50, 48))
        left = subject_pair(source["left_open"], source["left_closed"], 112)
        right = subject_pair(source["right_open"], source["right_closed"], 138)
        paste_pair(h1o, h1c, left, (0, 30))
        paste_pair(h1o, h1c, right, (620 - right[0].width, 5))
        save_pair(h1o, h1c, mask_from_alpha(h1o), output,
                  ("H1-main.png", "H1-main-closed.png", "H1-mask.png"))
        panel.close()
    elif layout_profile == "local-reference":
        h1o = Image.new("RGBA", (530, 148), (0, 0, 0, 0)); h1c = h1o.copy()
        panel = glass_panel(horizontal, (430, 79), 9, (0.5, 0.48))
        h1o.alpha_composite(panel, (50, 54)); h1c.alpha_composite(panel, (50, 54))
        left = subject_pair(source["left_open"], source["left_closed"], 108)
        right = subject_pair(source["right_open"], source["right_closed"], 144)
        paste_pair(h1o, h1c, left, (12, 31))
        paste_pair(h1o, h1c, right, (530 - right[0].width - 17, 2))
        save_pair(h1o, h1c, mask_from_alpha(h1o), output,
                  ("H1-main.png", "H1-main-closed.png", "H1-mask.png"))
        panel.close()
    else:
        h1o = cover_crop(horizontal, (620, 148), (0.5, 0.48)); h1c = h1o.copy()
        left = subject_pair(source["left_open"], source["left_closed"], 112)
        right = subject_pair(source["right_open"], source["right_closed"], 138)
        paste_pair(h1o, h1c, left, (8, 18)); paste_pair(h1o, h1c, right, (620-right[0].width-18, 5))
        save_pair(h1o, h1c, mask((620, 148), 12), output,
                  ("H1-main.png", "H1-main-closed.png", "H1-mask.png"))

    h2_size = (200, 30) if layout_profile == "local-reference" else (520, 44)
    h2_radius = 7 if layout_profile == "local-reference" else 9
    h2pm = mask(h2_size, h2_radius)
    h2p = (glass_panel(horizontal, h2_size, h2_radius)
           if layout_profile in {"compact-mascot", "local-reference"}
           else apply_mask(cover_crop(horizontal, h2_size), h2pm))
    h2p.save(output / "H2-pinyin.png", optimize=True)
    h2pm.save(output / "H2-pinyin-mask.png", optimize=True)
    if layout_profile in {"compact-mascot", "local-reference"}:
        h2o = glass_panel(horizontal, h2_size, h2_radius, (0.5, 0.54)); h2c = h2o.copy()
        save_pair(h2o, h2c, mask(h2_size, h2_radius), output,
                  ("H2-candidate.png", "H2-candidate-closed.png", "H2-candidate-mask.png"))
    else:
        h2o = cover_crop(horizontal, (620, 104), (0.5, 0.54)); h2c = h2o.copy()
        left = subject_pair(source["left_open"], source["left_closed"], 88)
        right = subject_pair(source["right_open"], source["right_closed"], 98)
        paste_pair(h2o, h2c, left, (8, 8)); paste_pair(h2o, h2c, right, (620-right[0].width-12, 3))
        save_pair(h2o, h2c, mask((620, 104), 10), output,
                  ("H2-candidate.png", "H2-candidate-closed.png", "H2-candidate-mask.png"))

    vertical = source["vertical_bg"]
    if layout_profile == "local-reference":
        v1o = Image.new("RGBA", (254, 377), (0, 0, 0, 0)); v1c = v1o.copy()
        panel = glass_panel(vertical, (210, 320), 10, (0.82, 0.5))
        v1o.alpha_composite(panel, (22, 29)); v1c.alpha_composite(panel, (22, 29))
        upper = subject_pair(source["left_open"], source["left_closed"], 94)
        lower = subject_pair(source["vertical_open"], source["vertical_closed"], 116)
        paste_pair(v1o, v1c, upper, (3, 3))
        paste_pair(v1o, v1c, lower, (254 - lower[0].width - 3, 258))
        save_pair(v1o, v1c, mask_from_alpha(v1o), output,
                  ("V1-main.png", "V1-main-closed.png", "V1-mask.png"))
        panel.close()
    else:
        v1o = cover_crop(vertical, (310, 280)); v1c = v1o.copy()
        pair = subject_pair(source["vertical_open"], source["vertical_closed"], 84)
        paste_pair(v1o, v1c, pair, (310-pair[0].width-8, 280-pair[0].height-8))
        save_pair(v1o, v1c, mask((310, 280), 12), output,
                  ("V1-main.png", "V1-main-closed.png", "V1-mask.png"))

    v2_pinyin_size = (200, 30) if layout_profile == "local-reference" else (310, 44)
    v2_radius = 7 if layout_profile == "local-reference" else 9
    v2pm = mask(v2_pinyin_size, v2_radius)
    v2p = (glass_panel(vertical, v2_pinyin_size, v2_radius, (0.82, 0.47))
           if layout_profile in {"compact-mascot", "local-reference"}
           else apply_mask(cover_crop(vertical, v2_pinyin_size, (0.5, 0.47)), v2pm))
    v2p.save(output / "V2-pinyin.png", optimize=True)
    v2pm.save(output / "V2-pinyin-mask.png", optimize=True)
    if layout_profile == "compact-mascot":
        v2o = glass_panel(vertical, (310, 72), 10, (0.82, 0.5)); v2c = v2o.copy()
        save_pair(v2o, v2c, mask((310, 72), 10), output,
                  ("V2-candidate.png", "V2-candidate-closed.png", "V2-candidate-mask.png"))
    elif layout_profile == "local-reference":
        v2o = glass_panel(vertical, (200, 120), 9, (0.82, 0.5)); v2c = v2o.copy()
        save_pair(v2o, v2c, mask((200, 120), 9), output,
                  ("V2-candidate.png", "V2-candidate-closed.png", "V2-candidate-mask.png"))
    else:
        v2o = cover_crop(vertical, (310, 236)); v2c = v2o.copy()
        pair = subject_pair(source["vertical_open"], source["vertical_closed"], 80)
        paste_pair(v2o, v2c, pair, (310-pair[0].width-8, 236-pair[0].height-8))
        save_pair(v2o, v2c, mask((310, 236), 12), output,
                  ("V2-candidate.png", "V2-candidate-closed.png", "V2-candidate-mask.png"))


def choose_font(size: int) -> ImageFont.ImageFont:
    for path in (Path("C:/Windows/Fonts/msyh.ttc"), Path("C:/Windows/Fonts/arial.ttf")):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def centered_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont,
                  fill: tuple[int, int, int, int]) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    draw.text(((24-(box[2]-box[0]))/2-box[0], (24-(box[3]-box[1]))/2-box[1]),
              text, font=font, fill=fill)


def build_icons(output: Path) -> None:
    directory = output / "status-icons"; directory.mkdir(exist_ok=True)
    states = {
        "normal": ((255,248,238,232),(211,183,121,255),(80,59,53,255)),
        "hover": ((246,216,215,255),(201,88,71,255),(185,71,57,255)),
        "down": ((201,88,71,255),(185,71,57,255),(255,248,238,255)),
    }
    labels = {"cn":"中", "en":"A", "full":"全", "half":"半"}
    for family in ("cn", "en", "full", "half", "cn-punctuation", "en-punctuation", "keyboard", "account", "menu"):
        for state, (background, border, foreground) in states.items():
            image = Image.new("RGBA", (24,24), (0,0,0,0)); draw = ImageDraw.Draw(image)
            draw.rounded_rectangle((1,1,22,22), radius=8, fill=background, outline=border, width=1)
            if family in labels:
                centered_text(draw, labels[family], choose_font(12 if family != "en" else 13), foreground)
            elif "punctuation" in family:
                draw.ellipse((6,12,9,15), fill=foreground); draw.ellipse((15,12,18,15), fill=foreground)
            elif family == "keyboard":
                for row in range(2):
                    for col in range(3):
                        x,y=6+col*5,8+row*5; draw.rectangle((x,y,x+3,y+3), fill=foreground)
                draw.line((6,18,18,18), fill=foreground)
            elif family == "account":
                draw.ellipse((9,6,15,12), outline=foreground, width=2); draw.arc((6,10,18,20),190,350,fill=foreground,width=2)
            else:
                for y in (8,12,16): draw.line((6,y,18,y), fill=foreground, width=2)
            image.save(directory / f"{family}-{state}.png", optimize=True)


def build_simplified_icons(output: Path) -> None:
    directory = output / "simplified-icons-30x30"; directory.mkdir(exist_ok=True)
    red = (217, 68, 54, 255)
    for filename, label, size in (("zhong-1.png", "中", 20), ("ying-1.png", "英", 18),
                                  ("A-1.png", "A", 21)):
        image = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); draw = ImageDraw.Draw(image)
        chosen = choose_font(size)
        box = draw.textbbox((0, 0), label, font=chosen)
        draw.text(((30 - (box[2] - box[0])) / 2 - box[0],
                   (30 - (box[3] - box[1])) / 2 - box[1] - 1),
                  label, font=chosen, fill=red)
        image.save(directory / filename, optimize=True)
    shirt = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); draw = ImageDraw.Draw(shirt)
    draw.polygon(((5, 8), (11, 4), (13, 7), (17, 7), (19, 4), (25, 8),
                  (22, 13), (20, 12), (20, 25), (10, 25), (10, 12), (8, 13)), fill=red)
    shirt.save(directory / "pifu-1.png", optimize=True)
    settings = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); draw = ImageDraw.Draw(settings)
    draw.line((8, 23, 22, 9), fill=red, width=5)
    draw.ellipse((4, 19, 11, 26), outline=red, width=3)
    draw.arc((17, 3, 27, 13), 15, 260, fill=red, width=4)
    settings.save(directory / "shezhi-1.png", optimize=True)


def build_status_idle(source: dict[str, Image.Image], output: Path,
                      layout_profile: str = "classic") -> None:
    if layout_profile == "compact-mascot":
        opened = Image.new("RGBA", (218, 200), (0, 0, 0, 0)); closed = opened.copy()
        draw_open = ImageDraw.Draw(opened); draw_closed = ImageDraw.Draw(closed)
        button_positions = ((8, 8), (42, 8), (76, 8), (8, 44), (8, 80), (8, 116))
        for xy in button_positions:
            box = (xy[0], xy[1], xy[0] + 27, xy[1] + 27)
            for draw in (draw_open, draw_closed):
                draw.rounded_rectangle(box, radius=9, fill=(236, 248, 255, 205),
                                       outline=(78, 137, 232, 220), width=2)
        pair = subject_pair(source["right_open"], source["right_closed"], 144)
        paste_pair(opened, closed, pair, (218 - pair[0].width - 4, 52))
        status_mask = mask_from_alpha(opened)
        save_pair(opened, closed, status_mask, output,
                  ("StatusBar-main.png", "StatusBar-main-closed.png", "StatusBar-mask.png"))
    elif layout_profile == "local-reference":
        opened = Image.new("RGBA", (302, 300), (0, 0, 0, 0)); closed = opened.copy()
        draw_open = ImageDraw.Draw(opened); draw_closed = ImageDraw.Draw(closed)
        pair = subject_pair(source["right_open"], source["right_closed"], 250)
        paste_pair(opened, closed, pair, (26, 5))
        button_positions = ((8, 169), (225, 72), (225, 141))
        for xy in button_positions:
            box = (xy[0], xy[1], xy[0] + 55, xy[1] + 55)
            for draw in (draw_open, draw_closed):
                draw.ellipse(box, fill=(255, 248, 238, 220),
                             outline=(217, 68, 54, 235), width=3)
        status_mask = mask_from_alpha(opened)
        save_pair(opened, closed, status_mask, output,
                  ("StatusBar-main.png", "StatusBar-main-closed.png", "StatusBar-mask.png"))
    else:
        status_mask = mask((210,42), 14)
        apply_mask(cover_crop(source["horizontal_bg"], (210,42), (0.5,0.52)), status_mask).save(
            output / "StatusBar-main.png", optimize=True)
        status_mask.save(output / "StatusBar-mask.png", optimize=True)
    build_icons(output)
    if layout_profile == "local-reference":
        build_simplified_icons(output)
    opened = cover_crop(source["idle_bg"], (150,134)); closed = opened.copy()
    pair = subject_pair(source["idle_open"], source["idle_closed"], 88)
    paste_pair(opened, closed, pair, ((150-pair[0].width)//2, 134-pair[0].height-4))
    save_pair(opened, closed, mask((150,134), 12), output,
              ("Idle-open.png", "Idle-closed.png", "Idle-mask.png"))


def audit(output: Path, layout_profile: str = "classic") -> dict[str, object]:
    failures = []
    specs = OUTPUT_SPECS_BY_PROFILE[layout_profile]
    for name, expected in specs.items():
        path = output / name
        if not path.exists(): failures.append(f"missing {name}"); continue
        with Image.open(path) as image:
            if image.size != expected: failures.append(f"{name}: size {image.size} != {expected}")
            if image.mode != "RGBA": failures.append(f"{name}: mode {image.mode} != RGBA")
            if name.endswith("-mask.png"):
                corners = [image.getpixel(point) for point in ((0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1))]
                if any(pixel != (0,0,0,255) for pixel in corners): failures.append(f"{name}: mask corners not opaque black")
    icons = list((output / "status-icons").glob("*.png"))
    if len(icons) != 27: failures.append(f"status icon count {len(icons)} != 27")
    simplified_icons = list((output / "simplified-icons-30x30").glob("*.png"))
    if layout_profile == "local-reference":
        if len(simplified_icons) != 5:
            failures.append(f"simplified icon count {len(simplified_icons)} != 5")
        for icon in simplified_icons:
            with Image.open(icon) as image:
                if image.size != (30, 30) or image.mode != "RGBA":
                    failures.append(f"{icon.name}: expected 30x30 RGBA, got {image.size} {image.mode}")
    return {"output": str(output.resolve()), "layout_profile": layout_profile,
            "assets": len(specs), "icons": len(icons),
            "simplified_icons": len(simplified_icons), "failures": failures}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--layout-profile", choices=sorted(OUTPUT_SPECS_BY_PROFILE),
                        default="classic")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    sources = load_sources(args.source_dir)
    try:
        build_modes(sources, args.output_dir, args.layout_profile)
        build_status_idle(sources, args.output_dir, args.layout_profile)
    finally:
        for image in sources.values(): image.close()
    report = audit(args.output_dir, args.layout_profile)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
