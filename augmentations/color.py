"""
Color / photometric augmentation operations.
All methods accept and return PIL Images.
"""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


class ColorAugmentor:
    """Collection of colour-space transformations."""

    # ------------------------------------------------------------------
    # Brightness / Contrast / Saturation
    # ------------------------------------------------------------------

    def adjust_brightness(self, img: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Adjust image brightness.
        factor < 1 darkens, factor > 1 brightens (1.0 = no change).
        """
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(max(0.1, factor))

    def adjust_contrast(self, img: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Adjust image contrast.
        factor < 1 reduces contrast, factor > 1 increases it.
        """
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(max(0.1, factor))

    def adjust_saturation(self, img: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Adjust colour saturation.
        factor = 0 produces greyscale, factor > 1 increases saturation.
        """
        enhancer = ImageEnhance.Color(img)
        return enhancer.enhance(max(0.0, factor))

    # ------------------------------------------------------------------
    # Hue shift
    # ------------------------------------------------------------------

    def hue_shift(self, img: Image.Image, shift: float = 10.0) -> Image.Image:
        """
        Shift the hue channel by *shift* degrees (0-360 range).
        """
        img_rgb = img.convert("RGB")
        arr = np.array(img_rgb, dtype=np.float32)

        # Convert RGB → HSV
        import colorsys

        h, w, _ = arr.shape
        result = arr.copy()
        for y in range(h):
            for x in range(w):
                r, g, b = arr[y, x] / 255.0
                hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
                hue = (hue + shift / 360.0) % 1.0
                nr, ng, nb = colorsys.hsv_to_rgb(hue, sat, val)
                result[y, x] = [nr * 255, ng * 255, nb * 255]

        # The pixel-loop above is very slow for large images – use OpenCV instead
        return self._hue_shift_cv2(img_rgb, shift)

    def _hue_shift_cv2(self, img: Image.Image, shift: float) -> Image.Image:
        """Fast hue shift via OpenCV HSV conversion."""
        import cv2

        arr = np.array(img, dtype=np.uint8)
        hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV).astype(np.int32)
        hsv[:, :, 0] = (hsv[:, :, 0] + int(shift / 2)) % 180  # OpenCV hue 0-179
        hsv = np.clip(hsv, 0, 255).astype(np.uint8)
        rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
        return Image.fromarray(rgb)

    # ------------------------------------------------------------------
    # Greyscale conversion
    # ------------------------------------------------------------------

    def gamma_correction(self, img: Image.Image, gamma: float = 1.2) -> Image.Image:
        """
        Apply gamma correction.
        gamma < 1 brightens, gamma > 1 darkens.
        """
        import numpy as np
        arr = np.array(img, dtype=np.float32) / 255.0
        corrected = np.power(arr, gamma)
        corrected = np.clip(corrected * 255, 0, 255).astype(np.uint8)
        return Image.fromarray(corrected)

    def to_grayscale(self, img: Image.Image) -> Image.Image:
        """Convert the image to greyscale (returns RGB with equal channels)."""
        return img.convert("L").convert("RGB")
