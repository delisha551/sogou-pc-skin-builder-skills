# SkinEditor and SSF

## Contents

1. Format identification
2. Editor import sequence
3. Color encoding
4. Working parameter set
5. Status-bar mapping
6. Pure static, dynamic, and mixed packages
7. Reopen and runtime validation

## 1. Format identification

Inspect every template before editing:

- ZIP signature `PK`: legacy editor project. Require a root `skin.ini`/`Skin.ini` and all referenced images.
- Header `Skin` plus little-endian version `3`: published Skin03 container. It is not a legacy editable project.
- Anything else: unknown; do not mutate until identified.

Do not convert Skin03 by renaming or recompressing it. Use an editable legacy template or rebuild a compatible project.

## 2. Editor import sequence

1. Copy the editable template SSF and open the copy in SkinEditor.
2. Set General metadata: name, author, date, description, version.
3. Set Display: Chinese/Latin fonts, size, pinyin, first candidate, normal candidate, composition-hint colors, GDI+ and large-font options.
4. Configure H1 single-window art, mask/stretch, pinyin margin, candidate margin, and separator.
5. Configure H2 pinyin and candidate windows independently.
6. Configure V1 single-window art and vertical candidate layout.
7. Configure V2 pinyin and candidate windows independently.
8. Configure status-bar art and each normal/hover/down button resource and coordinate.
9. Preview short and long input in every mode. Check horizontal and vertical stretching.
10. Save as a new SSF, close the editor, reopen the new file, and repeat the preview.

For local-only handoff, export the current image coordinates, layout/stretch values, button coordinates, and text margins to `SkinEditor-位置与文字手调说明.md`. Explicitly tell the user to move artwork and adjust margins in their own editor when the preview differs; these values are not self-calibrating.

Use the editor-generated key spelling exactly. Some versions use `pinyin_marge` and `zhongwen_marge`; do not “correct” these names to English `margin` in `skin.ini`.

## 3. Color encoding

Legacy `skin.ini` colors may be stored as BGR-style hex. A verified warm palette example is:

| Role | Visible RGB | INI value |
|---|---|---|
| Pinyin | `#A85B45` | `0x455ba8` |
| First candidate | `#D94436` | `0x3644d9` |
| Other candidates | `#8A554B` | `0x4b558a` |
| Composition hint | `#B57B6F` | `0x6f7bb5` |

Confirm colors in editor preview; do not assume a value is RGB merely because it looks like hex.

## 4. Working parameter set

Before entering values, confirm the asset layout profile. Do not reuse classic illustrated-panel margins for compact split windows or a transparent floating H1.

The following values come from a working 600×171 H1, 200 px split-window, and 200×120 V2 candidate implementation. Treat them as a tested baseline, not universal constants.

```ini
[Scheme_H1]
pic=skin1.gif
layout_horizontal=0,223,272
layout_vertical=0,54,8
separator=0x9ba2e7,100,160
pinyin_marge=84,8,100,160
zhongwen_marge=8,5,100,160

[Scheme_H2]
pinyin_pic=skin1_1.png
pinyin_layout_horizontal=0,84,79
pinyin_layout_vertical=0,0,1
pinyin_marge=7,3,40,30
zhongwen_pic=skin1_2.png
zhongwen_layout_horizontal=0,83,79
zhongwen_layout_vertical=0,1,1
zhongwen_marge=7,4,40,30

[Scheme_V1]
pic=skin2.png
layout_horizontal=0,129,113
layout_vertical=0,30,3
separator=0x9ba2e7,60,60
pinyin_marge=80,8,60,100
zhongwen_marge=8,100,60,100

[Scheme_V2]
pinyin_pic=skin2_1.png
pinyin_layout_horizontal=0,88,75
pinyin_layout_vertical=0,0,1
pinyin_marge=7,4,40,40
zhongwen_pic=skin2_2.png
zhongwen_layout_horizontal=0,87,73
zhongwen_layout_vertical=0,48,48
zhongwen_marge=8,15,40,40
```

Interpret `layout_*` only after checking the current template. In common legacy projects the final two numbers are fixed-side extents, leaving the middle as the stretch region. For a 200 px V2 background, `87 + 73` leaves a 40 px horizontal stretch band.

The baseline V2 vertical values `0,6,7` can deform bottom decoration when the candidate list grows. Prefer `0,48,48` for artwork designed with 48 px fixed top and bottom, then verify in the actual editor.

For pure static H1, change `pic` to a single-frame PNG/BMP resource and recalculate layout values only if dimensions change. Do not merely give a `.gif` extension to a single-frame static file.

For the compact mascot baseline (`H1 620×148`, `H2 520×44 + 520×44`, `V2 310×44 + 310×72`), start with:

```ini
[Scheme_H1]
layout_horizontal=0,112,144
layout_vertical=0,48,30
pinyin_margin=112,52,144,70
zhongwen_margin=112,78,144,12

[Scheme_H2]
pinyin_layout_horizontal=0,70,70
pinyin_layout_vertical=0,8,8
pinyin_marge=12,8,12,8
zhongwen_layout_horizontal=0,70,70
zhongwen_layout_vertical=0,8,8
zhongwen_marge=12,8,12,8

[Scheme_V2]
pinyin_layout_horizontal=0,70,70
pinyin_layout_vertical=0,8,8
pinyin_marge=12,8,12,8
zhongwen_layout_horizontal=0,70,70
zhongwen_layout_vertical=0,18,18
zhongwen_marge=12,12,12,12
```

These are starting values only. Font metrics, editor version, GDI+ mode, separator behavior, and the exact meaning of `margin` versus `marge` can shift visible text. If the exact editor/runtime was not previewed, provide the user with the current values and tell them which top/left/right/bottom fields to adjust.

The verified 200×30/200×120 local-reference parameters and 530×148/600×171 H1 anchor measurements are maintained in `local-skin-delivery.md`; use them as a separate profile rather than mixing them with the compact-mascot values above.

## 5. Status-bar mapping

Keep the status canvas and button coordinates stable. A working 218×200 example includes:

```ini
[StatusBar]
pic=bar.gif
cn_en_display=1
cn_en_pos=173,52
cn_en=cn1.png,en1.png,a1.png
biaodian_pos=63,1
biaodian=cn_biaodian1.bmp,en_biaodian1.bmp
biaodian_hover=cn_biaodian2.bmp,en_biaodian2.bmp
biaodian_down=cn_biaodian3.bmp,en_biaodian3.bmp
quan_ban_pos=43,1
quan_ban=quan1.bmp,ban1.bmp
quan_ban_hover=quan2.bmp,ban2.bmp
quan_ban_down=quan3.bmp,ban3.bmp
softkeyboard_pos=83,1
softkeyboard=key1.bmp
softkeyboard_hover=key2.bmp
softkeyboard_down=key3.bmp
menu_display=1
menu_pos=172,96
menu=menu1.png
skinmanager_display=1
skinmanager_pos=14,117
skinmanager=skinmanager1.png
```

Templates may add simplified/traditional, pinyin scheme, search, account, custom buttons, or separate on/off resources. Preserve every functional family present in the template unless the user deliberately removes the function and runtime testing confirms safety.

For a mascot status canvas, keep the canvas transparent outside the character and empty icon anchors. Place button resources over those anchors in SkinEditor; do not bake functional symbols into the background. Record every coordinate in the handoff because a plain strip coordinate set will not transfer to a 218×200 mascot canvas.

## 6. Pure static, dynamic, and mixed packages

Pure static SSF:

- H1/H2/V1/V2/status bar reference single-frame PNG/BMP resources;
- no GIF, SWF, SSW, or other animation dependency;
- open-eye keyframes and neutral petals/highlights;
- independently installable and named clearly.

Dynamic SSF:

- declare which resources animate and their frame/timing contract;
- keep a separate static fallback;
- avoid animation in text/stretch areas;
- validate runtime playback, not just GIF metadata.

Mixed SSF:

- list dynamic modes and static modes explicitly;
- do not represent it as the standalone static fallback;
- verify static split windows do not inherit dynamic layout assumptions.

Use `scripts/package_ssf.py` to copy a template, replace root entries, and patch keys. The tool does not replace SkinEditor visual preview; reopen the output after patching.

## 7. Reopen and runtime validation

After every editor save or deterministic patch:

1. run `scripts/inspect_ssf.py`;
2. confirm root INI, referenced resources, dimensions, frame counts, and scheme coverage;
3. reopen in SkinEditor;
4. inspect H1/H2/V1/V2 with short and long candidates;
5. install in Sogou Input Method and type real text;
6. test every status control and state;
7. record screenshots and the editor/runtime version.

Treat an editor-openable ZIP as structurally compatible, not automatically runtime-correct.
