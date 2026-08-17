from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
GENERATED = ROOT / "source" / "generated"
ORIGINALS = ROOT / "source" / "originals"
MASTERS = ROOT / "submission" / "masters"
STATIC = ROOT / "editor" / "static"
DELIVERY = ROOT / "交付"
QA = ROOT / "qa"
COMPOSE_SCRIPT = (
    ROOT.parents[1]
    / "skill"
    / "sogou-pc-skin-builder"
    / "scripts"
    / "compose_static_assets.py"
)
RESAMPLE = Image.Resampling.LANCZOS


def load_compose_module():
    spec = importlib.util.spec_from_file_location("compose_static_assets", COMPOSE_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load compose_static_assets.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def transparent_character(source: Path, destination: Path) -> Image.Image:
    """Remove ImageGen's neutral checkerboard by edge-connected flood filling."""
    image = Image.open(source).convert("RGB")
    flood = image.copy()
    marker = (255, 0, 255)
    ImageDraw.floodfill(flood, (0, 0), marker, thresh=42)
    alpha = Image.new("L", image.size, 255)
    flood_pixels = flood.load()
    alpha_pixels = alpha.load()
    for y in range(image.height):
        for x in range(image.width):
            if flood_pixels[x, y] == marker:
                alpha_pixels[x, y] = 0
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.65))
    rgba = image.convert("RGBA")
    rgba.putalpha(alpha)
    bounds = rgba.getchannel("A").getbbox()
    if not bounds:
        raise RuntimeError("Character extraction produced an empty image")
    cropped = rgba.crop(bounds)
    canvas = Image.new("RGBA", (1536, 1536), (0, 0, 0, 0))
    target = ImageOps.contain(cropped, (1340, 1340), RESAMPLE)
    canvas.alpha_composite(target, ((1536 - target.width) // 2, (1536 - target.height) // 2))
    canvas.save(destination, optimize=True)
    return canvas


def cover(image: Image.Image, size: tuple[int, int], anchor=(0.5, 0.5)) -> Image.Image:
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), RESAMPLE)
    left = round((resized.width - size[0]) * anchor[0])
    top = round((resized.height - size[1]) * anchor[1])
    return resized.crop((left, top, left + size[0], top + size[1]))


def prepare_masters() -> None:
    MASTERS.mkdir(parents=True, exist_ok=True)
    background = Image.open(GENERATED / "background-water-light-master.png").convert("RGBA")
    horizontal = cover(background, (3072, 1024), (0.5, 0.5))
    vertical = cover(background, (1536, 2048), (0.92, 0.5))
    idle = cover(background, (1536, 1536), (0.5, 0.55))
    horizontal.save(MASTERS / "bg-horizontal-master.png", optimize=True)
    vertical.save(MASTERS / "bg-vertical-master.png", optimize=True)
    idle.save(MASTERS / "bg-idle-master.png", optimize=True)
    character = transparent_character(
        GENERATED / "character-master-open.png", MASTERS / "character-master-open.png"
    )
    for name in (
        "character-idle-open.png", "character-idle-closed.png",
        "character-left-open.png", "character-left-closed.png",
        "character-right-open.png", "character-right-closed.png",
        "character-vertical-open.png", "character-vertical-closed.png",
    ):
        character.save(MASTERS / name, optimize=True)
    background.close()
    character.close()


def polish_panel(path: Path, radius: int) -> None:
    image = Image.open(path).convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        (1, 1, image.width - 2, image.height - 2),
        radius=radius,
        outline=(69, 123, 229, 180),
        width=2,
    )
    draw.rounded_rectangle(
        (3, 3, image.width - 4, image.height - 4),
        radius=max(2, radius - 2),
        outline=(255, 255, 255, 190),
        width=1,
    )
    image.alpha_composite(overlay)
    image.save(path, optimize=True)


def centered_label(image: Image.Image, label: str, size: int = 15) -> None:
    draw = ImageDraw.Draw(image)
    chosen = font(size, bold=True)
    box = draw.textbbox((0, 0), label, font=chosen)
    x = (image.width - (box[2] - box[0])) / 2 - box[0]
    y = (image.height - (box[3] - box[1])) / 2 - box[1] - 1
    draw.text((x + 1, y + 1), label, font=chosen, fill=(255, 255, 255, 210))
    draw.text((x, y), label, font=chosen, fill=(31, 76, 158, 255))


def tile_base(size: int = 30) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (1, 1, size - 2, size - 2), radius=9,
        fill=(238, 248, 255, 238), outline=(84, 142, 235, 235), width=2,
    )
    draw.arc((4, 4, size - 5, size - 5), 205, 340, fill=(131, 202, 255, 190), width=2)
    return image


def recolor_skin_icon(size: int = 30) -> Image.Image:
    source = Image.open(ORIGINALS / "pifu-1.png").convert("RGBA").resize((size, size), RESAMPLE)
    alpha = source.getchannel("A")
    fill = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pixels = fill.load()
    for y in range(size):
        t = y / max(1, size - 1)
        color = (
            round(117 * (1 - t) + 41 * t),
            round(194 * (1 - t) + 92 * t),
            round(255 * (1 - t) + 226 * t),
            255,
        )
        for x in range(size):
            pixels[x, y] = color
    fill.putalpha(alpha)
    highlight = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(highlight).arc((7, 5, size - 8, size - 8), 205, 325, fill=(255, 255, 255, 210), width=2)
    fill.alpha_composite(highlight)
    source.close()
    return fill


def settings_icon(size: int = 30) -> Image.Image:
    image = tile_base(size)
    draw = ImageDraw.Draw(image)
    center = size // 2
    for angle in range(0, 360, 45):
        import math
        rad = math.radians(angle)
        x1 = center + math.cos(rad) * 7
        y1 = center + math.sin(rad) * 7
        x2 = center + math.cos(rad) * 10
        y2 = center + math.sin(rad) * 10
        draw.line((x1, y1, x2, y2), fill=(35, 82, 166, 255), width=3)
    draw.ellipse((7, 7, size - 8, size - 8), fill=(89, 151, 239, 255), outline=(31, 76, 158, 255), width=2)
    draw.ellipse((12, 12, size - 13, size - 13), fill=(240, 249, 255, 255))
    return image


def make_delivery_icons() -> dict[str, Image.Image]:
    icons = {}
    for key, label in (("cn", "中"), ("en", "英"), ("a", "A")):
        image = tile_base()
        centered_label(image, label, 14 if key != "a" else 16)
        icons[key] = image
    icons["skin"] = recolor_skin_icon()
    icons["settings"] = settings_icon()
    return icons


def state_variant(icon: Image.Image, state: str) -> Image.Image:
    icon = icon.resize((24, 24), RESAMPLE)
    if state == "normal":
        return icon
    overlay = Image.new("RGBA", icon.size, (77, 151, 255, 44 if state == "hover" else 100))
    result = Image.alpha_composite(icon, overlay)
    if state == "down":
        result = ImageOps.autocontrast(result.convert("RGB"), cutoff=1).convert("RGBA")
    return result


def simple_status_icon(label: str) -> Image.Image:
    image = tile_base()
    centered_label(image, label, 12)
    return image


def build_status_icons(delivery_icons: dict[str, Image.Image]) -> None:
    directory = STATIC / "status-icons"
    directory.mkdir(parents=True, exist_ok=True)
    for old_icon in directory.glob("*.png"):
        old_icon.unlink()
    families = {
        "cn": delivery_icons["cn"], "en": delivery_icons["en"], "a": delivery_icons["a"],
        "skin": delivery_icons["skin"], "settings": delivery_icons["settings"],
        "cn-punctuation": simple_status_icon("。，"), "en-punctuation": simple_status_icon(".,"),
        "full": simple_status_icon("全"), "half": simple_status_icon("半"),
        "keyboard": simple_status_icon("⌨"),
    }
    for family, icon in families.items():
        for state in ("normal", "hover", "down"):
            state_variant(icon, state).save(directory / f"{family}-{state}.png", optimize=True)
    for image in families.values():
        if image not in delivery_icons.values():
            image.close()


def combine_split(top: Path, bottom: Path, destination: Path) -> None:
    first = Image.open(top).convert("RGBA")
    second = Image.open(bottom).convert("RGBA")
    width = max(first.width, second.width)
    image = Image.new("RGBA", (width, first.height + second.height), (0, 0, 0, 0))
    image.alpha_composite(first, ((width - first.width) // 2, 0))
    image.alpha_composite(second, ((width - second.width) // 2, first.height))
    image.save(destination, optimize=True)
    first.close(); second.close(); image.close()


def deliver() -> None:
    DELIVERY.mkdir(parents=True, exist_ok=True)
    mapping = {
        "StatusBar-main.png": "状态栏.png",
        "H1-main.png": "横排合窗口.png",
        "V1-main.png": "竖排合窗口.png",
    }
    for source, target in mapping.items():
        shutil.copy2(STATIC / source, DELIVERY / target)
    combine_split(STATIC / "H2-pinyin.png", STATIC / "H2-candidate.png", DELIVERY / "横排分窗口.png")
    combine_split(STATIC / "V2-pinyin.png", STATIC / "V2-candidate.png", DELIVERY / "竖排分窗口.png")
    icons = make_delivery_icons()
    names = {"cn": "小图标-中.png", "en": "小图标-英.png", "a": "小图标-A.png", "skin": "小图标-皮肤.png", "settings": "小图标-设置.png"}
    for key, image in icons.items():
        image.save(DELIVERY / names[key], optimize=True)
    build_status_icons(icons)
    for image in icons.values():
        image.close()


def contact_sheet() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    paths = [
        DELIVERY / "横排合窗口.png", DELIVERY / "横排分窗口.png",
        DELIVERY / "竖排合窗口.png", DELIVERY / "竖排分窗口.png",
        QA / "状态栏-编辑器摆放预览.png",
    ]
    sheet = Image.new("RGB", (1320, 1260), (239, 244, 252))
    draw = ImageDraw.Draw(sheet)
    draw.text((36, 24), "深海蓝灵 · 静态皮肤资产总览", font=font(30, True), fill=(29, 67, 130))
    y = 90
    for path in paths:
        image = Image.open(path).convert("RGBA")
        checker = Image.new("RGB", image.size, (246, 248, 252))
        cdraw = ImageDraw.Draw(checker)
        for cy in range(0, image.height, 16):
            for cx in range(0, image.width, 16):
                if (cx // 16 + cy // 16) % 2:
                    cdraw.rectangle((cx, cy, cx + 15, cy + 15), fill=(225, 231, 240))
        checker.paste(image, (0, 0), image)
        sheet.paste(checker, (40, y))
        draw.text((680, y + 8), f"{path.name}  {image.width}×{image.height}", font=font(20), fill=(45, 71, 112))
        y += max(80, image.height + 28)
        image.close(); checker.close()
    sheet.save(QA / "静态资产总览.png", optimize=True)
    sheet.close()


def status_editor_preview() -> None:
    base = Image.open(STATIC / "StatusBar-main.png").convert("RGBA")
    placements = (
        ("cn-normal.png", (8, 8)),
        ("cn-punctuation-normal.png", (42, 8)),
        ("full-normal.png", (76, 8)),
        ("keyboard-normal.png", (8, 44)),
        ("skin-normal.png", (8, 80)),
        ("settings-normal.png", (8, 116)),
    )
    for name, xy in placements:
        icon = Image.open(STATIC / "status-icons" / name).convert("RGBA")
        base.alpha_composite(icon, xy)
        icon.close()
    base.save(QA / "状态栏-编辑器摆放预览.png", optimize=True)
    base.close()


def main() -> None:
    for directory in (MASTERS, STATIC, DELIVERY, QA):
        directory.mkdir(parents=True, exist_ok=True)
    prepare_masters()
    compose = load_compose_module()
    status_icon_dir = STATIC / "status-icons"
    status_icon_dir.mkdir(parents=True, exist_ok=True)
    for old_icon in status_icon_dir.glob("*.png"):
        old_icon.unlink()
    sources = compose.load_sources(MASTERS)
    try:
        compose.build_modes(sources, STATIC, "compact-mascot")
        compose.build_status_idle(sources, STATIC, "compact-mascot")
    finally:
        for image in sources.values():
            image.close()
    for name, radius in (("V1-main.png", 12),):
        polish_panel(STATIC / name, radius)
    report = compose.audit(STATIC, "compact-mascot")
    report["output"] = "editor/static"
    deliver()
    status_editor_preview()
    contact_sheet()
    report["status_icons"] = len(list((STATIC / "status-icons").glob("*.png")))
    report["delivery_files"] = sorted(path.name for path in DELIVERY.glob("*.png"))
    (QA / "build-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
