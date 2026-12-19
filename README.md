# graft-heic

HEIC and HEIF loading for [Graft](https://github.com/afterlab/graft), as a separate plugin, through
[pillow-heif](https://github.com/bigcat88/pillow_heif). It adds one node, **Load image (HEIC)** (`LoadImageHEIC`,
category I/O), which returns an image and a mask like the built-in Load image node.

It is a separate repository because pillow-heif's wheels bundle LGPL (and, for encoding, GPL) codec libraries and HEVC is
patent-encumbered. Read [NOTICE](NOTICE).

## Install

```sh
graft plugin add https://github.com/afterlab/graft-heic
graft env sync graftext.heic
```

`graft plugin add` shows the repository and the commit before it installs. The plugin joins the torch environment of the
built-in packs (`environment.group = "torch"`), so there is no second copy of torch. It runs on the CPU.

## Node

| Input | Meaning |
|---|---|
| `file` | a `.heic`, `.heif` or `.hif` file |
| `icc` | `convert to sRGB` (default): convert from the embedded profile, usually Display P3; `ignore`: keep the stored values |

Outputs: `image` (RGB, 8 bit) and `mask` (the file's transparency, transparent = selected; empty without alpha).
EXIF orientation is applied. Limits: only the primary image of a multi-image file (a burst, a Live Photo) is read; 10-bit
and HDR files are read at 8 bits; depth maps and gain maps are ignored.

## Tests

`python -m unittest discover -s tests`, run with the plugin's Python environment (`graft env status` shows its interpreter):
size, orientation, the Display P3 conversion and the empty mask, on the files below.

## Example and test files

`examples/input/photo-rotated.heic` is the same picture stored turned by 90 degrees with EXIF orientation 6; it loads upright, like
`photo.heic`. `examples/load-heic.graft` (run it from the repository folder: `graft run examples/load-heic.graft`) loads `input/photo-display-p3.heic` (converted to sRGB) and `input/photo.heic` and saves both as
PNG. All three files hold the same picture, a photo-like fox that was generated with Graft (Z-Image Turbo, Apache-2.0; no real
animal or person) with a strip of saturated colour patches under it, where Display P3 and sRGB differ most. They were encoded once with pillow-heif (HEVC, quality 80). `photo-display-p3.heic` carries an embedded
Display P3 profile, as iPhone photos do, with its pixels converted to P3, so loading it with `convert to sRGB` gives back the
colours of `photo.heic` and loading it with `ignore` gives the stored, duller-looking values. `photo-rotated.heic` was made from `photo.heic` with pillow-heif. This plugin only reads HEIC; no
HEIC encoder is part of it or of this repository.
