# Asset contract

## Contents

1. Design gate
2. Source master contract
3. Image-generation rules
4. Static editor outputs
5. Masks, safe zones, and stretch zones
6. Visual QA

## 1. Design gate

Freeze these values before generation:

- skin name, one-sentence description, category, country, color, and tags;
- original character/source ownership and permitted references;
- static, dynamic, or mixed release targets;
- required H1/H2/V1/V2/status-bar/idle modes;
- named layout profile and the intended topology of every mode, including whether unused canvas must remain transparent;
- palette, font family, pinyin, first-candidate, normal-candidate, and hint colors;
- prohibited content and submission limits;
- editor/template SSF and verified runtime version.

Keep role boundaries clear:

- backgrounds create atmosphere and clean text-safe regions;
- character cutouts establish identity;
- status icons communicate function;
- decorations stay at edges;
- SkinEditor renders pinyin, candidates, indices, and functional text.

## 2. Source master contract

Use stable semantic names. These dimensions are recommended master sizes, not mandatory model-output sizes.

| Asset | Recommended source size | Purpose |
|---|---:|---|
| `bg-horizontal-master.png` | 3072×1024 | H1/H2 background source |
| `bg-vertical-master.png` | 1536×2048 | V1/V2 background source |
| `bg-idle-master.png` | 1536×1536 | idle/status component source |
| `character-idle-open/closed.png` | 1536×1536 RGBA | idle blink pair |
| `character-left-open/closed.png` | 1536×1536 RGBA | H1/H2 left avatar |
| `character-right-open/closed.png` | 1536×1536 RGBA | H1/H2 right character |
| `character-vertical-open/closed.png` | 1536×1536 RGBA | V1/V2 corner character |
| `character-promo-open/closed.png` | 1536×2048 RGBA | store detail composition |
| `bg-promo-master.png` | 2000×1400 | 500×350 detail background |
| `decorations.png` | 2048×1536 RGBA | independent edge ornaments |

Store original model outputs separately from cleaned production PNGs. Never overwrite accepted open-eye masters while creating eye edits.

## 3. Image-generation rules

Use `imagegen` with the smallest complete set of reference images:

1. character identity reference;
2. layout/proportion reference when needed;
3. palette/material reference when needed.

For backgrounds:

- request no people, words, fake words, controls, or complete input boxes;
- reserve 65%-70% of horizontal width as low-detail text space;
- reserve the left 70%-75% of vertical layouts for candidates;
- keep decorations at non-stretching edges;
- exclude logos, watermarks, URLs, QR codes, third-party characters, torii, shrines, amulets, ritual bells, and strong religious symbols unless the user has explicitly chosen and cleared such content.

For characters:

- generate one accepted open-eye master for each pose;
- edit that exact image to half/closed eyes;
- keep canvas, alpha, pose, face, hair, clothing, hands, lighting, and all non-eye pixels fixed;
- retain 10%-15% transparent safety space;
- inspect at final target height, not only at source resolution.

For transparency:

- prefer native RGBA;
- otherwise use a uniform chroma key that does not occur in the subject;
- remove the key using soft matte and slight edge contraction;
- compare light, dark, and checkerboard composites;
- resize premultiplied RGB and alpha together to avoid colored fringes.

Do not ask the model to draw final Chinese titles, pinyin, candidates, indices, punctuation, or status labels. Add them deterministically or let SkinEditor render them.

## 4. Static editor outputs

Choose a layout profile from the visual reference before using dimensions. These two profiles are supported baselines, not interchangeable defaults.

### Classic illustrated panels

| Mode | Output | Size | Character placement |
|---|---|---:|---|
| H1 | main + mask | 620×148 | left height ≈112, right height ≈138 |
| H2 | pinyin + mask | 520×44 | no character |
| H2 | candidates + mask | 620×104 | left height ≈88, right height ≈98 |
| V1 | main + mask | 310×280 | right-bottom height ≈84 |
| V2 | pinyin + mask | 310×44 | no character |
| V2 | candidates + mask | 310×236 | right-bottom height ≈80 |
| Status | bar + mask | 210×42 | functional controls only |
| Idle | open/closed + mask | 150×134 | centered height ≈88 |
| Icons | each state | 24×24 | identical coordinates in all states |

### Compact split windows with mascot status

| Mode | Output | Size | Composition |
|---|---|---:|---|
| H1 | main + alpha-derived mask | 620×148 | transparent canvas; slim panel about 520×70 at center; characters overlap both ends |
| H2 | pinyin + mask | 520×44 | small rounded rectangle, no character |
| H2 | candidates + mask | 520×44 | same height as pinyin, small rounded rectangle, no character |
| V1 | main + mask | 310×280 | reference-dependent illustrated single window |
| V2 | pinyin + mask | 310×44 | small rounded rectangle, no character |
| V2 | candidates + mask | 310×72 | slightly taller small rectangle, no character |
| Status | mascot + alpha-derived mask | 218×200 | transparent character canvas with empty 24×24 icon anchors around the character |
| Icons | each state | 24×24 | identical coordinates in all states |

### Verified local-reference source kit

| Mode | Output | Size | Composition |
|---|---|---:|---|
| H1 | main + alpha-derived mask | 530×148 | transparent canvas, central panel, left character near `(13,31)`, right character near `(387,2)` |
| H2 | pinyin + candidates | 200×30 each | no character; `x=70..130` stretch band |
| V1 | main + alpha-derived mask | 254×377 | transparent ornate panel; upper-left and lower-right characters |
| V2 | pinyin | 200×30 | no character; `x=70..130` stretch band |
| V2 | candidates | 200×120 | no character; `x=70..130`, `y=48..72` stretch bands |
| Status source | mascot + alpha-derived mask | 302×300 | transparent canvas, central character, three empty round button bases |
| Simplified icons | five normal icons | 30×30 | `中`, `英`, `A`, skin/T-shirt, settings/wrench |

This is a design/import source profile. Dynamic runtime H1/status resources use 600×171 and 218×200 respectively. Do not confuse source canvas sizes with packaged runtime GIF sizes.

Rules that override either table:

- Match topology before decoration. A reference with a floating slim panel and transparent space must not become an opaque full-canvas rectangle.
- Split-window artwork is independent from single-window artwork. Do not copy H1/V1 characters into H2/V2 unless the brief explicitly requests illustrated split windows.
- H2 candidate height should normally equal H2 pinyin height. V2 candidate height may be modestly taller for vertical candidate rows; do not default to a large illustrated panel.
- Choose `strip` or `mascot` status explicitly. A mascot status needs a transparent character master plus empty button anchors; a strip status is controls-only.

Treat dimensions as a contract only after confirming the chosen template. A final runtime skin may use a different H1 canvas such as 600×171 and status-bar canvas such as 218×200.

Build all static delivery images from the open-eye keyframe. Keep closed/half images as animation sources, not hidden dynamic dependencies in a pure static package.

Required status families usually include:

- Chinese/English;
- Chinese/English punctuation;
- full/half width;
- soft keyboard;
- account/passport;
- menu;
- optional simplified/traditional and full/dual pinyin controls when present in the template.

Each interactive icon needs normal, hover, and down states. Change color/brightness/border only; keep geometry fixed.

## 5. Masks, safe zones, and stretch zones

Legacy masks commonly use opaque RGBA grayscale:

- black corners `(0,0,0,255)` = hidden;
- white interior `(255,255,255,255)` = visible;
- gray anti-aliased boundary = partial edge.

For irregular transparent H1 or mascot status canvases, derive the mask from the composed alpha channel. A full rounded-rectangle mask is incorrect because it makes intentionally unused canvas opaque.

Default character-exclusion zones:

- H1 text zone: approximately `x=112..476`;
- H2 candidates: approximately `x=100..515`;
- V1/V2: keep character out of the left candidate-number region.

Stretch-safe backgrounds must keep the repeated center nearly flat. For a 200 px split-window image, a conservative horizontal region is `x=70..130`, leaving 70 px fixed on both sides. For a 200×120 vertical candidate image, start with `x=70..130`, `y=48..72`, then test long lists in SkinEditor.

Never place flowers, knots, faces, borders with unique corners, or readable symbols inside a repeat/stretch region.

## 6. Visual QA

Create contact sheets showing:

- every mode at actual size and enlarged on a checkerboard;
- open/closed pairs side by side;
- all status icon families and states;
- masks with corner and center samples;
- candidate safe zones and stretch rectangles.
- transparent-canvas bounds for floating H1 and mascot status profiles.

Fail production assets for:

- black, white, cyan, or colored fringes;
- transparent RGB dirt that becomes visible after GIF conversion;
- character drift outside eye regions;
- text or generated pseudo-text;
- lost hair ornaments, malformed hands, or cropped sleeves;
- character/decorations entering candidate zones;
- ambiguous functional icons at 24 px.
