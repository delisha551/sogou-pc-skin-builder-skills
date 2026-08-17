---
name: sogou-pc-skin-builder
description: Build, repair, package, and validate Windows Sogou PC input-method skins from a visual concept or existing artwork. Use when Codex needs to create static or dynamic `.ssf` skins, generate and prepare H1/H2/V1/V2/status-bar assets, provide production-ready image prompts and crop/resize specifications when image tools or multimodal inspection are unavailable, hand off manual Photoshop/Figma composition, configure or document Sogou SkinEditor layout/stretch/margin/color/button parameters, inspect legacy ZIP SSF or Skin03 containers, or produce submission images, wallpaper, metadata, and QA reports.
---

# Sogou PC Skin Builder

Produce a traceable Sogou PC skin from design brief through image generation, editor assembly, SSF packaging, and submission QA. Treat static and dynamic delivery as separate release targets even when one mixed package contains both.

## Start safely

1. Inspect the workspace, existing assets, editor/template SSF, and final-output folders before writing.
2. Preserve source art and existing SSF files. Write new work to a versioned project directory unless the user explicitly authorizes replacement.
3. Run `scripts/bootstrap_project.py` for a new project. For an existing project, map its folders to `assets/skin-project.example.json` without reorganizing user files unnecessarily.
4. Record assumptions in `project.json`: theme, source ownership, target modes, static/dynamic releases, editor path, reference template, fonts, colors, and submission profile.
5. Never claim installation, editor preview, animation playback, or upload success without direct evidence.

## Select a capability path

Audit image-generation, image-inspection/composition, and SkinEditor access independently before promising deliverables. Read `references/manual-production-fallback.md` whenever any one is unavailable.

- **Direct production**: generate, inspect, compose, package, and validate the requested artifacts when all required tools are available.
- **Image prompt handoff**: when image generation or multimodal inspection is unavailable, do not invent visual details or claim images were produced. Deliver `图像生成提示词与参数.md` from `assets/image-generation-handoff.example.md`, with one prompt contract per required image, then resume composition after the user returns generated masters.
- **Manual composition handoff**: when images exist but deterministic alpha cleanup, cropping, or composition cannot be performed, provide exact canvas, alpha-bounds scaling, crop anchors, layer order, filenames, and acceptance checks.
- **SkinEditor handoff**: when SkinEditor cannot be operated, deliver `SkinEditor-位置与文字手调说明.md` from `assets/skineditor-handoff.example.md`. Include imports, fonts/colors, stretch values, margins, status coordinates, preview tests, and which values remain unverified.

Treat these paths as capability fallbacks, not project failures. A prompt-only handoff is `generation-ready`, not `asset-ready`; an editor instruction handoff is `editor-ready`, not `SSF-verified`.

## Select the workflow

- **Static skin**: complete stages 1-7. Use only single-frame PNG/BMP assets inside the static SSF.
- **Dynamic skin**: complete stages 1-3, then stage 4. Pause at the manual-composition gate if Photoshop/Figma work is required. Resume only after the user supplies merged full frames or GIFs. Continue through stages 5-7.
- **Mixed skin**: document which modes are dynamic and which are static. A common layout is dynamic H1/status bar with static H2/V1/V2.
- **Existing SSF repair**: inspect first with `scripts/inspect_ssf.py`; change only the requested resources or `skin.ini` keys; reopen and validate afterward.
- **Submission-only work**: load `references/submission-qa.md`, verify the SSF and regenerate only missing promotional assets.
- **Local-skin production only**: read `references/local-skin-delivery.md`; deliver editor/import assets and an installable SSF without store images. Classify the result as static install-ready, mixed/dynamic install-ready, or dynamic rebuildable.

## Stage 1: Freeze the design contract

Read `references/asset-contract.md` before generating or composing art.

Define:

- original character identity and evidence of rights;
- theme name, description, tags, category, and country;
- palette and deterministic text colors;
- H1/H2/V1/V2/status-bar coverage;
- the layout topology for each mode: full-panel or transparent mascot H1, compact or illustrated split windows, and strip or mascot status bar;
- central text-safe zones and stretch-safe regions;
- prohibited content, text, logos, watermarks, URLs, QR codes, and strong religious elements;
- whether deliverables include a pure static SSF, dynamic SSF, mixed SSF, wallpaper, and store images.

Fail the gate if required modes, rights, source images, or output targets are unknown. Do not let a concept image become a production asset without transparency, text, edge, and scale checks.

## Stage 2: Generate production masters

When a callable image-generation/editing capability is available, use the `imagegen` skill for every AI image generation or edit. Announce its use and follow its reference-image rules. Otherwise switch to the image prompt handoff; do not stop with a generic suggestion to “use an image generator.”

Generate backgrounds separately from characters. Generate no UI text, fake text, status symbols, or complete candidate rows. Produce one accepted open-eye master per pose; derive half/closed eyes by editing that exact master. Keep all non-eye pixels aligned.

Prefer genuine RGBA. When unavailable, generate on a uniform chroma-key background and remove it deterministically. Inspect hair, tassels, sleeves, transparent corners, halos, and actual-size previews.

Store prompts, source references, iterations, dimensions, and acceptance results in a generation manifest.

For a prompt handoff, give separate prompts for backgrounds, character cutouts, decorations, status mascot, and simplified icons. Include a shared style/identity block, per-asset positive and negative prompts, closest generator aspect ratio, working canvas, final canvas, transparency or chroma-key method, crop/fit rule, and target filename. If the model cannot inspect an attached reference, say so and preserve it as a user-supplied image-reference placeholder instead of guessing its palette or character traits.

## Stage 3: Build static editor assets

Use the target dimensions and safe zones in `references/asset-contract.md` unless the template editor project proves different values.

Build:

- H1 single-window background and mask;
- H2 pinyin/candidate backgrounds and masks;
- V1 single-window background and mask;
- V2 pinyin/candidate backgrounds and masks;
- status-bar background, mask, and all normal/hover/down button states;
- optional idle component;
- open-eye static keyframes and a contact sheet.

Freeze a named layout profile before composition. Do not infer that H2/V2 candidate windows should contain characters or be taller merely because H1/V1 do. When the reference shows a slim input panel floating between edge characters, keep the unused H1 canvas genuinely transparent. For a mascot status bar, compose a transparent character canvas with empty icon anchors; do not substitute a plain rectangular strip.

Use `local-reference` when the requested local kit should follow the verified 530×148 H1, 254×377 V1, 302×300 status source, 200×30/200×120 split windows, and five 30×30 simplified icon structure documented in `references/local-skin-delivery.md`.

Use deterministic crop, alpha-bounds scaling, fixed coordinates, and masks. Do not bake pinyin, candidates, indices, or functional labels into stretchable backgrounds. Test masks, exact sizes, alpha corners, open/closed alignment, safe zones, and icon state completeness.

## Stage 4: Build dynamic assets

Read `references/dynamic-workflow.md` completely.

1. Create aligned open/half/closed eye states.
2. Lock canvas, panel, borders, text-safe zones, character anchors, and functional button bases.
3. Prepare a zero-padded frame manifest and manual handoff package.
4. If manual Photoshop/Figma composition is required, stop and give the user exact layer order, frame names, frame duration, origin `(0, 0)`, and export settings. Do not simulate completion.
5. When merged RGBA frames return, validate order and geometry, then encode with `scripts/encode_animation.py`.
6. Inspect animation on light, dark, and checkerboard backgrounds. Fix matte fringes before packaging.

## Stage 5: Configure SkinEditor and SSF

Read `references/skineditor-and-ssf.md` before changing an SSF or giving editor parameters.

Distinguish:

- legacy editor project: ZIP-based `.ssf` with root `skin.ini`;
- published `Skin03`: encrypted/compressed runtime container, not directly editable by the legacy editor.

Use SkinEditor for user-visible import/preview when available. Configure every scheme explicitly; test long horizontal and vertical candidate lists so decorations remain outside stretch zones. Save to a new SSF, close it, reopen it, and confirm each mode.

Treat text margins as preview-dependent editor parameters, not artwork facts. If SkinEditor/runtime preview is unavailable, record them as initial values and hand the user a mode-by-mode adjustment note instead of claiming alignment is final.

For local-skin handoff, always create `SkinEditor-位置与文字手调说明.md`. Include image/stretch values, both H1 character anchors, status button coordinates, current text margins, and an explicit prompt for the user to move images or adjust margins until their editor preview is correct.

If SkinEditor is unavailable, expand that handoff into a complete click-by-click import/configuration guide. Distinguish editor-adjustable text margins, stretch values, colors, and status coordinates from characters/decorations already baked into PNG/GIF files; move baked artwork in an image editor and reimport it rather than implying SkinEditor can move independent layers.

For deterministic root-resource replacement or INI patches, use `scripts/package_ssf.py`. Run it only on a copied template. Never rename a Skin03 file and pretend it became editable.

## Stage 6: Create submission assets

Read `references/submission-qa.md`.

Use real skin renders or editor screenshots in promotional material. Add titles and sample input deterministically after image generation. Produce only the files required by the selected submission profile, plus local-only contact sheets and reports.

Keep upload assets separate from masters and QA images. Mark local-only files clearly so they are not uploaded accidentally.

Skip promotional/store images when the selected scope is local-skin production only.

## Stage 7: Validate and hand off

Run:

```powershell
python scripts/inspect_ssf.py path\to\skin.ssf
python scripts/validate_delivery.py path\to\submission-directory --ssf path\to\skin.ssf
python scripts/validate_local_skin_kit.py path\to\local-delivery
```

Also verify manually:

- install, switch, type, mode changes, uninstall, and reinstall;
- H1/H2/V1/V2 and status-bar controls;
- 100%, 125%, and 150% Windows scale;
- at least five minutes of continuous input for dynamic skins;
- loop seams, UI stability, transparent edges, and text readability;
- name/description/tag consistency and prohibited-content review.

Report what passed, what was not tested, current package size, dynamic/static mode coverage, and any upload-form dependency. Do not collapse warnings into a generic “passed”.
Report text-margin values separately when they were not verified in the exact SkinEditor/runtime version.

When fallback deliverables were used, report the highest evidenced state explicitly: `generation-ready`, `asset-ready`, `editor-ready`, `SSF-structurally-verified`, or `runtime-verified`. Never advance a state merely because instructions or prompts were delivered.

## Bundled resources

- `references/asset-contract.md`: source masters, dimensions, safe zones, image-generation and static-asset rules.
- `references/dynamic-workflow.md`: eye-state production, frame timing, manual Photoshop/Figma gate, GIF/APNG encoding.
- `references/skineditor-and-ssf.md`: SkinEditor import sequence, colors, margins, nine-slice parameters, status-bar mappings, static/dynamic packaging.
- `references/submission-qa.md`: store/wallpaper dimensions, limits, content review, runtime and delivery checklist.
- `references/local-skin-delivery.md`: verified local-only folder structure, exact reference dimensions, editor anchors, static/dynamic completeness levels, and known gaps.
- `references/manual-production-fallback.md`: capability audit, prompt-pack contract, resize/crop/alpha rules, manual composition, and SkinEditor-only handoff rules.
- `assets/skin-project.example.json`: reusable project configuration template.
- `assets/local-skin-kit.example.json`: machine-readable local-reference dimensions, anchors, timing, and handoff requirements.
- `assets/image-generation-handoff.example.md`: copyable per-asset prompt, size, crop, transparency, filename, and acceptance template.
- `assets/skineditor-handoff.example.md`: copyable local SkinEditor import, color, stretch, margin, coordinate, and preview template.
- `assets/animation-frame-manifest.csv`: 15-frame status-bar and horizontal example timeline.
- `scripts/bootstrap_project.py`: initialize a non-destructive project structure and config.
- `scripts/compose_static_assets.py`: compose and audit H1/H2/V1/V2/status/idle static assets from accepted masters.
- `scripts/encode_animation.py`: validate ordered RGBA frames and encode GIF/APNG previews.
- `scripts/package_ssf.py`: copy/patch a legacy ZIP SSF without modifying the template.
- `scripts/inspect_ssf.py`: classify and structurally validate SSF files.
- `scripts/validate_delivery.py`: validate final upload assets and summarize SSF mode coverage.
- `scripts/validate_local_skin_kit.py`: validate local-only static/mixed/rebuildable kit completeness without requiring submission images.
