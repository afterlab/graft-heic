# graft-heic

HEIC and HEIF loading for [Graft](https://github.com/afterlab/graft), as a separate plugin, through
[pillow-heif](https://github.com/bigcat88/pillow_heif). It adds one node, **Load image (HEIC)** (`LoadImageHEIC`,
category I/O), which returns an image and a mask like the built-in Load image node.

It is a separate repository because pillow-heif's wheels bundle LGPL (and, for encoding, GPL) codec libraries and HEVC is
patent-encumbered. Read [NOTICE](NOTICE).

## Install

```sh
graft plugin add --yes <path-or-git-source-of-this-repository>
graft env sync graftext.heic
```

## Node

| Input | Meaning |
|---|---|
| `file` | a `.heic`, `.heif` or `.hif` file |
| `icc` | `convert to sRGB` (default): convert from the embedded profile, usually Display P3; `ignore`: keep the stored values |

Outputs: `image` (RGB, 8 bit) and `mask` (the file's transparency, transparent = selected; empty without alpha).
EXIF orientation is applied. Limits: only the primary image of a multi-image file (a burst, a Live Photo) is read; 10-bit
and HDR files are read at 8 bits; depth maps and gain maps are ignored.
