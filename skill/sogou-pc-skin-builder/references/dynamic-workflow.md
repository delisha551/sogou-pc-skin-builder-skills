# Dynamic workflow

## Contents

1. Dynamic scope
2. Key-state creation
3. Timeline
4. Manual Photoshop/Figma gate
5. Encoding and edge repair
6. Runtime QA

## 1. Dynamic scope

Declare mode coverage before work starts. A practical mixed package may use:

- H1: dynamic GIF;
- status bar: dynamic GIF;
- H2/V1/V2: static PNG;
- store list/detail images: dynamic GIF independent of runtime resources.

A true dynamic release and a pure static fallback are separate SSFs. Do not call a mixed SSF a pure static fallback.

## 2. Key-state creation

Start with an accepted transparent open-eye master. Create half and closed states by precise image edits. Paste only feathered eye regions back onto the open master and restore the original alpha channel.

Lock:

- canvas size and origin;
- character body anchor;
- cream panel and red/gold border;
- candidate safe zone;
- status functional circles and button bases;
- major flowers and unique corners.

Allow restrained motion only at edges: eye states, one or two pixels of hair/tassel movement, low-opacity petals, or subtle light points. Never animate the candidate text zone or control coordinates.

## 3. Timeline

Use the selected timing manifest as the contract; frame count is not universal. The general example uses 15 ordered frames at 167 ms for editable PNG/APNG delivery. GIF stores time in 10 ms units, so use 170 ms when necessary. The example manifest is `assets/animation-frame-manifest.csv`.

The verified local-reference runtime instead uses:

- H1: 600×171, 15 frames, 200 ms each, 3000 ms total;
- status: 218×200, 14 frames, frame 3 held for 400 ms and all other frames 200 ms, 3000 ms total.

Match per-frame outline count to the actual GIF/manifest count. Do not add a synthetic fifteenth status frame merely to match the general example.

Recommended horizontal sequence:

- left avatar blink: frames 2-4;
- right character blink: frames 7-11;
- open stable frames at the beginning and end;
- petals follow periodic paths whose last-to-first step is continuous.

Recommended status sequence:

- first blink: frames 3-5;
- second, slightly longer blink: frames 9-12;
- functional circles and lower control bases remain unchanged.

Use zero-padded names: `HW1-000.png` through `HW1-014.png`, and `SB1-000.png` through `SB1-014.png`.

## 4. Manual Photoshop/Figma gate

Pause here when the user must merge layers manually. Supply a handoff package containing:

- open/half/closed aligned source states;
- isolated petal/tassel overlays where applicable;
- static shell or accepted open master;
- frame manifest;
- contact sheet showing intended eye states;
- exact canvas size and frame origin;
- layer order and export instructions.

Photoshop/Figma instructions:

1. Import frames in lexical filename order.
2. Fix every frame's top-left coordinate to `(0, 0)`.
3. Do not auto-trim frames by content bounds.
4. Keep the panel, border, text-safe zone, and controls in identical coordinates.
5. Set 167 ms per editable frame, infinite loop.
6. Export full-canvas RGBA PNG frames. Prefer PNG sequence or APNG for the handback.
7. If exporting GIF manually, use 256 colors, transparency on, no matte, low/no dithering, infinite loop, and full frames.

State clearly that work is waiting for the merged PNG frames. Do not continue from unmerged eye states as if the dynamic asset existed.

## 5. Encoding and edge repair

After the user returns merged frames, run:

```powershell
python scripts/encode_animation.py frames --pattern "HW1-*.png" --gif horizontal.gif --apng horizontal.png --duration-ms 167
```

For a runtime-size export:

```powershell
python scripts/encode_animation.py frames --pattern "HW1-*.png" --gif skin1.gif --size 600x171 --duration-ms 200 --colors 255
```

The encoder validates ordering, identical canvas sizes, RGBA data, and frame count. For transparent GIF, reserve one palette entry for transparency and inspect edge quality afterward.

If fringes appear:

1. resize premultiplied RGB and alpha together;
2. apply an explicit alpha threshold at final size;
3. create a shared global palette across frames;
4. prevent opaque pixels from using the transparency index;
5. optionally add a 1 px warm-white outline outside the visible alpha mask;
6. inspect on white, dark gray, and saturated blue backgrounds.

Keep warm outlines outside the artwork. Do not expand them into the candidate panel or bake test backgrounds into the GIF.

## 6. Runtime QA

Verify:

- first-to-last loop seam;
- no face, hair, kimono, border, or flower drift;
- no double eyes or cross-fade ghosts;
- candidate panel and controls remain pixel-stable;
- transparent corners and no matte contamination;
- expected frame count, durations, infinite loop, and package resource names;
- five minutes of continuous typing without interaction lag or window drift;
- reasonable idle CPU usage; simplify frame count/change area when excessive.

Store frame contact sheets and light/dark comparisons under `qa/`, not in the upload folder.

For a local-only dynamic handoff, also follow `local-skin-delivery.md`. Final GIFs plus outline layers are install-ready but not rebuildable. A rebuildable handoff must retain every merged full-canvas RGBA frame and the timing manifest in addition to outline/matte layers and previews.
