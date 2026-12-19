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
| `icc` (advanced) | `convert to sRGB` (default): convert from the embedded profile, usually Display P3; `ignore`: keep the stored values |
| `mask_from` (advanced) | `alpha` (default): the file's alpha, 1 = opaque, and 1 everywhere without alpha, as in Load image; `selection`: transparent pixels are selected, empty without alpha |

Outputs: `image` (RGB, 8 bit) and `mask` (see `mask_from`). Up to 0.1.0 the mask was always the selection; a workflow saved with
that version keeps it, because opening it sets `mask_from` to `selection`.
EXIF orientation is applied. Limits: only the primary image of a multi-image file (a burst, a Live Photo) is read; 10-bit
and HDR files are read at 8 bits; depth maps and gain maps are ignored.

## Tests

`python -m unittest discover -s tests`, run with the plugin's Python environment (`graft env status` shows its interpreter):
size, orientation, the Display P3 conversion (on the files below) and the mask with and without alpha.

## Example and test files

`examples/input/photo-rotated.heic` is the same picture stored turned by 90 degrees with EXIF orientation 6; it loads upright, like
`photo.heic`. `examples/load-heic.graft` (run it from the repository folder: `graft run examples/load-heic.graft`) loads `input/photo-display-p3.heic` (converted to sRGB) and `input/photo.heic` and saves both as
PNG. All three files hold the same picture, a photo-like fox that was generated with Graft (Z-Image Turbo, Apache-2.0; no real
animal or person) with a strip of saturated colour patches under it, where Display P3 and sRGB differ most. They were encoded once with pillow-heif (HEVC, quality 80). `photo-display-p3.heic` carries an embedded
Display P3 profile, as iPhone photos do, with its pixels converted to P3, so loading it with `convert to sRGB` gives back the
colours of `photo.heic` and loading it with `ignore` gives the stored, duller-looking values. `photo-rotated.heic` was made from `photo.heic` with pillow-heif. This plugin only reads HEIC; no
HEIC encoder is part of it or of this repository.
