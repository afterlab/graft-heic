"""LoadImageHEIC: a HEIC or HEIF photo as an image and a mask, read with Pillow and pillow-heif."""

from __future__ import annotations

import io
from pathlib import Path

import graft as g
import numpy as np
import torch
from graft import In, Out
from PIL import Image, ImageCms, ImageOps

_REGISTERED = False


def _register() -> None:
    global _REGISTERED
    if not _REGISTERED:
        import pillow_heif

        pillow_heif.register_heif_opener()
        _REGISTERED = True


def open_heic(path: Path) -> Image.Image:
    _register()
    try:
        img = Image.open(path)
        img.load()
        return img
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise g.UserError(f"cannot read the HEIC image {path.name}: {exc}") from exc


def to_srgb(img: Image.Image, profile: bytes | None) -> Image.Image:
    """Convert from the embedded ICC profile (phones write Display P3) to sRGB: relative colorimetric with black point
    compensation; a profile that is sRGB already, or one lcms cannot read, leaves the pixels as they are."""
    if not profile or img.mode not in ("RGB", "RGBA"):
        return img
    try:
        src = ImageCms.ImageCmsProfile(io.BytesIO(profile))
        if ImageCms.getProfileDescription(src).strip().lower().startswith("srgb"):
            return img
        dst = ImageCms.createProfile("sRGB")
        flags = ImageCms.Flags.BLACKPOINTCOMPENSATION
        converted = ImageCms.profileToProfile(img.convert("RGB"), src, dst, renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC, outputMode="RGB", flags=flags)
    except (ImageCms.PyCMSError, OSError, ValueError):
        return img
    if img.mode == "RGBA":
        converted.putalpha(img.getchannel("A"))
    return converted


@g.node(
    id="LoadImageHEIC",
    version="1.0",
    title="Load image (HEIC)",
    category="image/io",
    keywords=["heic", "heif", "iphone", "photo", "open image", "import image"],
    description="Read a HEIC or HEIF photo (the format phones write) as an image and a mask. The pose is applied (EXIF "
                "orientation), 10-bit files are read at 8 bits, and the picture is converted from its embedded colour profile "
                "(usually Display P3) to sRGB unless icc is set to ignore. The mask is the image's transparency "
                "(transparent = selected) and empty when the file has none. Only the primary image is read.",
    inputs=[
        In("file", "File<image/heic>", extensions=[".heic", ".heif", ".hif"], widget=g.w.image()),
        In("icc", "String", default="convert to sRGB", choices=["convert to sRGB", "ignore"], label="ICC profile",
           description="What to do with the embedded colour profile: convert the pixels to sRGB, or use them as stored."),
    ],
    outputs=[Out("image", "Image"), Out("mask", "Mask")],
    device="cpu",
)
def load_image_heic(ctx: g.Context, *, file, icc: str = "convert to sRGB") -> dict:
    path = Path(file.path)
    img = open_heic(path)
    profile = img.info.get("icc_profile")
    img = ImageOps.exif_transpose(img)
    if icc != "ignore":
        img = to_srgb(img, profile)
    has_alpha = img.mode in ("RGBA", "LA", "PA")
    rgba = img.convert("RGBA")
    w, h = rgba.size
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    image = torch.from_numpy(np.ascontiguousarray(arr[..., :3]))[None]
    mask = 1.0 - torch.from_numpy(np.ascontiguousarray(arr[..., 3]))[None] if has_alpha else torch.zeros(1, h, w)
    ctx.log.info("%s: %dx%d%s%s", path.name, w, h, ", with alpha" if has_alpha else "", f", ICC profile {'checked' if profile and icc != 'ignore' else 'not used'}")
    return {"image": g.ImageValue(image), "mask": g.MaskValue(mask)}
