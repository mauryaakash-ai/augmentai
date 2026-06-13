"""
Geometric augmentation operations.
All methods accept and return PIL Images.
"""
import numpy as np
from PIL import Image


class GeometricAugmentor:
    """Collection of geometric image transformations."""

    # ------------------------------------------------------------------
    # Rotation
    # ------------------------------------------------------------------

    def rotate(self, img: Image.Image, angle: float) -> Image.Image:
        """Rotate the image by *angle* degrees (counter-clockwise)."""
        return img.rotate(angle, expand=True, fillcolor=(128, 128, 128))

    # ------------------------------------------------------------------
    # Flips
    # ------------------------------------------------------------------

    def horizontal_flip(self, img: Image.Image) -> Image.Image:
        """Flip the image left-right."""
        return img.transpose(Image.FLIP_LEFT_RIGHT)

    def vertical_flip(self, img: Image.Image) -> Image.Image:
        """Flip the image top-bottom."""
        return img.transpose(Image.FLIP_TOP_BOTTOM)

    # ------------------------------------------------------------------
    # Crop / Resize
    # ------------------------------------------------------------------

    def random_crop(self, img: Image.Image, scale: float = 0.8) -> Image.Image:
        """
        Randomly crop a sub-region of *scale* relative size and resize back.
        scale – fraction of the original dimensions to keep (0 < scale <= 1).
        """
        scale = max(0.1, min(scale, 1.0))
        w, h = img.size
        new_w = int(w * scale)
        new_h = int(h * scale)

        # Random top-left corner
        left = np.random.randint(0, max(1, w - new_w))
        top = np.random.randint(0, max(1, h - new_h))
        cropped = img.crop((left, top, left + new_w, top + new_h))
        return cropped.resize((w, h), Image.LANCZOS)

    def resize(self, img: Image.Image, width: int, height: int) -> Image.Image:
        """Resize the image to the given dimensions."""
        return img.resize((width, height), Image.LANCZOS)

    # ------------------------------------------------------------------
    # Translation
    # ------------------------------------------------------------------

    def translate(self, img: Image.Image, tx: float, ty: float) -> Image.Image:
        """
        Translate (shift) the image.
        tx, ty – fractional shift relative to image dimensions (-1 to 1).
        """
        w, h = img.size
        shift_x = int(tx * w)
        shift_y = int(ty * h)

        from PIL import ImageChops
        return ImageChops.offset(img, shift_x, shift_y)

    # ------------------------------------------------------------------
    # Scaling
    # ------------------------------------------------------------------

    def scale(self, img: Image.Image, scale_x: float, scale_y: float) -> Image.Image:
        """
        Scale the image by (scale_x, scale_y) factors and centre-crop/pad
        back to the original size.
        """
        w, h = img.size
        new_w = max(1, int(w * scale_x))
        new_h = max(1, int(h * scale_y))
        scaled = img.resize((new_w, new_h), Image.LANCZOS)

        # Centre-crop or pad to original size
        canvas = Image.new("RGB", (w, h), (128, 128, 128))
        paste_x = (w - new_w) // 2
        paste_y = (h - new_h) // 2
        canvas.paste(scaled, (paste_x, paste_y))
        return canvas

    # ------------------------------------------------------------------
    # Shearing
    # ------------------------------------------------------------------

    def center_crop(self, img: Image.Image, scale: float = 0.9) -> Image.Image:
        """
        Crop the centre of the image and resize back to original dimensions.
        scale – fraction to keep (e.g. 0.9 = keep central 90%).
        """
        w, h = img.size
        new_w = int(w * scale)
        new_h = int(h * scale)
        left = (w - new_w) // 2
        top  = (h - new_h) // 2
        cropped = img.crop((left, top, left + new_w, top + new_h))
        return cropped.resize((w, h), Image.LANCZOS)

    def zoom(self, img: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Zoom in/out by scaling and centre-cropping/padding.
        factor > 1 zooms in, factor < 1 zooms out.
        """
        return self.scale(img, factor, factor)

    def auto_crop(self, img: Image.Image, pad_fraction: float = 0.1) -> Image.Image:
        """
        Smart auto-crop: detects the main content region using edge information
        and crops to the tightest bounding box, then pads by pad_fraction and
        resizes back to the original dimensions.

        pad_fraction – extra border to keep around the detected content (0-0.5).
        """
        import cv2

        arr  = np.array(img, dtype=np.uint8)
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

        # Edge map → threshold → find bounding box of non-background region
        edges  = cv2.Canny(gray, 30, 100)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

        coords = cv2.findNonZero(closed)
        if coords is None:
            return img  # nothing detected – return unchanged

        x, y, w, h = cv2.boundingRect(coords)
        W, H = arr.shape[1], arr.shape[0]

        # Add padding
        pad_x = int(w * pad_fraction)
        pad_y = int(h * pad_fraction)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(W, x + w + pad_x)
        y2 = min(H, y + h + pad_y)

        cropped = img.crop((x1, y1, x2, y2))
        return cropped.resize((W, H), Image.LANCZOS)

    def shear(self, img: Image.Image, shear: float = 0.2) -> Image.Image:
        """
        Apply a horizontal shear transformation.
        shear – shear factor (e.g. 0.2 for a gentle shear).
        """
        import math

        w, h = img.size
        # Affine transform data for PIL: (a, b, c, d, e, f)
        # where new_x = a*x + b*y + c, new_y = d*x + e*y + f
        a = 1
        b = shear
        c = -shear * h / 2  # keep centre stable
        d = 0
        e = 1
        f = 0
        return img.transform(
            (w, h),
            Image.AFFINE,
            (a, b, c, d, e, f),
            resample=Image.BILINEAR,
            fillcolor=(128, 128, 128),
        )
