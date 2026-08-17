# Local skin production kit

Use this profile when the user wants files for making or installing a local Sogou PC skin, not store-submission images. Keep submission assets out of this kit unless separately requested.

## Completeness levels

Classify the requested handoff before building:

1. **Static install-ready**: all H1/H2/V1/V2/status/icon resources plus a pure-static SSF whose active mode references contain no GIF/SWF/SSW.
2. **Mixed/dynamic install-ready**: the static resources plus final runtime GIFs and an SSF that references them. Full editable frame sources are optional.
3. **Dynamic rebuildable**: mixed/dynamic install-ready plus the complete merged RGBA frame sequences, timing manifest, outline/matte layers, and encoding settings needed to reproduce the final GIFs.

Do not call level 2 a complete editable dynamic project. Do not call a mixed SSF a static SSF.

## Verified local-reference profile

The profile is derived from `skills/搜狗skills设计参考` and is intended as a reproducible topology/dimension baseline.

### Static design assets

| Deliverable | Size | Requirements |
|---|---:|---|
| Horizontal single window | 530×148 RGBA | transparent outside the panel/characters; slim panel; two edge characters |
| Horizontal split pinyin | 200×30 RGBA | no text; horizontal stretch band `x=70..130` |
| Horizontal split candidates | 200×30 RGBA | same height as pinyin; no character |
| Vertical single window | 254×377 RGBA | transparent outside ornate panel; characters at upper-left and lower-right |
| Vertical split pinyin | 200×30 RGBA | no text; horizontal stretch band `x=70..130` |
| Vertical split candidates | 200×120 RGBA | stretch band `x=70..130`, `y=48..72` |
| Mascot status design source | 302×300 RGBA | transparent canvas; character plus three empty round control bases |
| Simplified icons | 30×30 RGBA | `中`, `英`, `A`, skin/T-shirt, settings/wrench; transparent background |

The measured 530×148 horizontal reference places its major character regions approximately at:

- left character: `x=13..84`, `y=31..139`;
- right character: `x=387..497`, `y=2..146`;
- stable central panel band: about `y=54..132`;
- unused canvas and all four corners remain alpha-transparent.

These are visual anchors, not text margins. Tell the user to adjust image positions and text margins in SkinEditor when their characters have different proportions.

Before GIF encoding, zero RGB values wherever alpha is zero or use a premultiplied-alpha resize path. The inspected 530×148/254×377/302×300 design PNGs retain hidden RGB colors in fully transparent pixels; this is usually harmless for PNG display but can leak colored fringes during palette conversion.

### Simplified icon policy

The verified SSF uses the five 30×30 icons as single normal-state resources. Other legacy controls remain 20×20 BMP state families inside the template. For a minimal local kit, five normal icons are sufficient only when the SSF omits hover/down keys or deliberately reuses the normal asset. Generate normal/hover/down variants when the target template declares those keys.

## Verified dynamic runtime profile

| Runtime resource | Size | Frames/timing | Loop |
|---|---:|---|---:|
| Horizontal H1 GIF | 600×171 | 15 frames × 200 ms; total 3000 ms | infinite |
| Mascot status GIF | 218×200 | 14 frames; frame 3 is 400 ms, others 200 ms; total 3000 ms | infinite |

Measured H1 runtime anchors:

- left character: approximately `x=13..120`;
- right character: approximately `x=440..580`;
- stable panel band: approximately `y=62..151`;
- canvas alpha bounds: `(3,2)..(596,167)` with transparent corners.

Dynamic local-reference extras:

- one final horizontal GIF and one final status GIF;
- one static 1 px warm-white outline layer per canvas;
- zero-padded per-frame outline layers matching each GIF's frame count;
- a dark-background edge preview for each canvas;
- optional test GIFs, but do not duplicate byte-identical test/final files unless the user wants audit provenance.

Outline-only PNGs are not full animation source frames. A rebuildable dynamic kit must additionally retain the full merged RGBA frames and their timing manifest.

## Verified SSF parameters

The inspected `春樱绘愿.ssf` is a legacy ZIP project with 47 entries and no missing references. It is mixed/dynamic, not pure static:

- H1: `skin1.gif`, 600×171, 15 frames;
- H2: `skin1_1.png` and `skin1_2.png`, both 200×30;
- V1: `skin2.png`, 254×377;
- V2: `skin2_1.png` 200×30 and `skin2_2.png` 200×120;
- Status: `bar.gif`, 218×200, 14 frames.

Keep the verified starting values available in the editor handoff:

```ini
[Scheme_H1]
layout_horizontal=0,179,227
layout_vertical=0,54,8
pinyin_marge=84,8,100,160
zhongwen_marge=8,5,100,160

[Scheme_H2]
pinyin_layout_horizontal=0,84,79
pinyin_layout_vertical=0,0,1
pinyin_marge=7,3,40,30
zhongwen_layout_horizontal=0,83,79
zhongwen_layout_vertical=0,1,1
zhongwen_marge=7,4,40,30

[Scheme_V1]
layout_horizontal=0,129,113
layout_vertical=0,30,3
pinyin_marge=80,8,60,100
zhongwen_marge=8,100,60,100

[Scheme_V2]
pinyin_layout_horizontal=0,88,75
pinyin_layout_vertical=0,0,1
pinyin_marge=7,4,40,40
zhongwen_layout_horizontal=0,2,2
zhongwen_layout_vertical=0,6,7
zhongwen_marge=8,15,40,40
```

Verified status coordinates include `cn_en=173,52`, punctuation `63,1`, full/half `43,1`, keyboard `83,1`, skin manager `14,117`, and settings/menu `172,96`. These values depend on the exact 218×200 artwork and must be adjusted when the mascot or empty control circles move.

## Required local handoff structure

```text
local-delivery/
  skin-name.ssf
  横排合窗口.png
  竖排.png
  状态栏.png
  分窗口静态PNG/
    01-横排分窗口-拼音-200x30.png
    02-横排分窗口-候选词-200x30.png
    03-竖排分窗口-拼音-200x30.png
    04-竖排分窗口-候选词-200x120.png
    拉伸参数说明.txt
  简化图标-30x30/
    zhong-1.png
    ying-1.png
    A-1.png
    pifu-1.png
    shezhi-1.png
  图像生成提示词与参数.md        # image-generation fallback only
  SkinEditor-位置与文字手调说明.md
  gif-outline-v2/             # dynamic only
  animation/merged-frames/    # rebuildable dynamic only
  animation/timing-manifest.csv
```

The position handoff is mandatory. It must list canvas sizes, image/stretch values, status coordinates, current text margins, and a reminder that the user should move images or adjust margins in SkinEditor until their actual preview is aligned.

When image generation is unavailable, `图像生成提示词与参数.md` is the valid first-stage delivery instead of fabricated PNGs. It must follow `manual-production-fallback.md`, cover every required image, and label the package `generation-ready`, not `asset-ready`. When SkinEditor is unavailable, expand the mandatory position handoff with the full import and adjustment sequence from `assets/skineditor-handoff.example.md` and label editor/runtime verification as pending.

## Completeness warning for the inspected reference folder

The folder is complete for installing/reusing the existing mixed/dynamic skin. It is not complete for either of these stronger claims:

- **Pure-static install-ready**: missing a pure-static SSF and runtime-ready static replacements for the active 600×171 H1 GIF and 218×200 status GIF.
- **Dynamic rebuildable**: missing the complete merged RGBA H1/status frame sequences and an explicit timing manifest; the present per-frame files are outline layers only.

It also lacks a standalone H1/V1/status image-position handoff; those values currently exist only inside `skin.ini` or must be inferred from the artwork.
