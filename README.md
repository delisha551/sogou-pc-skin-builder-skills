# Sogou PC Skin Builder Skills

Build, package, and validate static or animated Sogou PC input-method skins with AI-assisted artwork, production-ready prompt handoff, SkinEditor guidance, SSF utilities, and a complete static example project.

用于设计、制作、打包和验证搜狗 PC 输入法静态及动态皮肤，包含 AI 制图、无图像能力时的提示词降级、SkinEditor 参数配置、SSF 检查工具与完整样品。

## Repository structure

```text
skill/
  sogou-pc-skin-builder/       # Complete portable skill
examples/
  深海蓝灵-静态皮肤-v1/         # Static skin example, source assets and QA artifacts
README.md
LICENSE
ASSET_NOTICE.md
```

The skill entry point is [`skill/sogou-pc-skin-builder/SKILL.md`](skill/sogou-pc-skin-builder/SKILL.md). Keep its `references/`, `assets/`, and `scripts/` directories together when installing it on another platform. `agents/openai.yaml` is optional Codex UI metadata and can be ignored by platforms that do not support it.

## Capabilities

- Static, dynamic, and mixed Sogou PC skin workflows
- H1/H2/V1/V2 and mascot-style status-bar composition
- Transparent canvas, stretch-safe zones, masks, margins, and icon-state rules
- Production-ready image prompts, dimensions, crop anchors, and alpha instructions when direct image generation is unavailable
- Legacy ZIP SSF inspection, deterministic packaging, and local-delivery validation
- SkinEditor import, font/color, stretch, text-margin, and status-coordinate handoff
- Separate evidence states from `generation-ready` through `runtime-verified`

## Install the skill

Copy the complete directory:

```text
skill/sogou-pc-skin-builder
```

into the target platform's skills directory. If the platform accepts only one instruction file, use `SKILL.md` as the entry point but make the bundled resources available at the same relative paths.

## Example project

`examples/深海蓝灵-静态皮肤-v1` contains generated masters, exact-size editor assets, masks, status icons, editable legacy SSF packages, local delivery files, build code, and QA reports.

The example's text margins were not verified in every SkinEditor/Sogou version. Follow `交付/文字对齐-请在SkinEditor中手调.md` and perform editor/runtime testing before production use.

To rebuild the raster assets, install Python 3 and Pillow, then run from the repository root:

```powershell
python examples/深海蓝灵-静态皮肤-v1/build_deepblue_assets.py
```

Sogou SkinEditor and Sogou Input Method are Windows applications and are not distributed in this repository.

## Validation

```powershell
python skill/sogou-pc-skin-builder/scripts/inspect_ssf.py path/to/skin.ssf
python skill/sogou-pc-skin-builder/scripts/validate_local_skin_kit.py path/to/local-delivery
```

## Licensing

Code, skill instructions, scripts, templates, and documentation are licensed under the MIT License. Example/reference artwork and generated skin assets have separate terms described in [ASSET_NOTICE.md](ASSET_NOTICE.md).
