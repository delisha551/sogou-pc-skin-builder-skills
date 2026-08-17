# Submission and QA

## Contents

1. Upload artifact profile
2. Promotional composition
3. Content and rights review
4. SSF and runtime review
5. Handoff report

## 1. Upload artifact profile

Use the current upload form as final authority. The following profile is a conservative working baseline:

| Artifact | Size | Format | Suggested limit |
|---|---:|---|---:|
| Wallpaper preview | 344×169 | JPG | 600 KiB |
| Wallpaper | 1920×1080 | JPG | 7 MiB |
| List/search image | 420×210 | PNG/GIF | 600 KiB |
| Promotion banner | 320×110 | PNG | 100 KB |
| Square promotion | 150×150 | PNG | 100 KB |
| Detail image | 500×350 | PNG/GIF | 600 KiB |
| PC skin | `.ssf` | legacy ZIP/runtime-supported | warn above 600 KiB |

Do not enforce the historical 600 KiB SSF guidance as an absolute rule when the current form accepts more; report the size and validate against the actual form.

Keep these folders separate:

- `submission/upload/`: only files to upload;
- `submission/masters/`: high-resolution masters;
- `qa/`: contact sheets, edge checks, screenshots, reports;
- `package/`: versioned SSF releases.

## 2. Promotional composition

Use actual runtime/editor art, not an unrelated concept mockup.

- List image: recognizable skin silhouette and title at thumbnail size.
- Banner/square: clear character crop with simple background and no gray/black alpha fringe.
- Detail GIF: show the real skin, stable title, and readable example input; keep animation subtle.
- Wallpaper: match the skin theme but avoid elements prohibited by the submission policy.
- Add Chinese text deterministically after image generation and proofread character by character.

For GIF size reduction, prefer fewer colors, shared palette, limited change regions, and fewer frames before reducing dimensions or destroying edge quality.

## 3. Content and rights review

Manually inspect every master and upload file for:

- spelling errors, fake text, unsupported emoji/special characters;
- URLs, QR codes, watermarks, signatures, account handles, or calls to follow/share;
- third-party logos, packaging, mascots, slogans, or copied skin elements;
- unauthorized characters, celebrities, film/TV/anime assets, or unclear source rights;
- sexual, violent, hateful, illegal, harmful, or youth-inappropriate content;
- religious advocacy, strong religious symbols, shrines, torii, ritual objects, amulets, or superstition themes when prohibited by the selected review profile;
- mismatch among name, image, tags, category, description, and wallpaper.

Automated image dimensions cannot prove content compliance. Record a human visual-review result separately.

## 4. SSF and runtime review

Structural checks:

- recognized container type;
- root `skin.ini` and no missing references;
- correct name/author/description;
- H1/H2/V1/V2/status-bar resource coverage;
- expected dynamic/static file types and frame metadata;
- stretch values match image geometry;
- package size and duplicate final versions are explained.

Runtime checks:

- install, switch, input, mode changes, status controls, uninstall, reinstall;
- 100%, 125%, and 150% Windows scaling;
- short and long horizontal/vertical candidates;
- five minutes of continuous typing for dynamic skins;
- no loop jumps, panel drift, button movement, clipping, or unacceptable CPU use;
- screenshot evidence from the final package, not a pre-final preview.

Run:

```powershell
python scripts/validate_delivery.py submission\upload --ssf package\skin.ssf
```

Treat warnings as unresolved until the actual upload form or runtime test clears them.

## 5. Handoff report

Report:

- final absolute paths and release labels;
- static/dynamic/mixed mode matrix;
- SSF format, entry count, size, missing references, and frame metadata;
- each submission image's dimensions, format, frame count, and size;
- automated test results;
- manual editor/runtime/content checks performed;
- checks not performed and why;
- known risks, especially SSF size, stretch behavior, animation playback, rights, and prohibited imagery.

Never say “all passed” when installation, SkinEditor reopen, upload-form validation, or manual content review has not occurred.
