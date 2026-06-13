"""
Weather simulation augmentations for robust CV models.
All methods accept and return PIL Images.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


class WeatherAugmentor:
    """Simulate rain, fog, snow, sun flare, shadows."""

    def add_rain(self, img: Image.Image, intensity: float = 0.3) -> Image.Image:
        """
        Add rain effect.
        intensity: 0.0 (none) to 1.0 (heavy rain).
        """
        arr = np.array(img, dtype=np.uint8)
        h, w = arr.shape[:2]

        # Create rain streaks
        rain_layer = np.zeros_like(arr, dtype=np.uint8)
        num_drops = int(intensity * 1000)

        for _ in range(num_drops):
            x = np.random.randint(0, w)
            y = np.random.randint(0, h)
            length = np.random.randint(10, 30)
            y2 = min(y + length, h - 1)
            thickness = np.random.choice([1, 2])
            rain_layer[y:y2, x:x+thickness] = [200, 200, 200]

        # Blend
        alpha = 0.5
        blended = cv2.addWeighted(arr, 1-alpha*intensity, rain_layer, alpha*intensity, 0)
        return Image.fromarray(blended)

    def add_fog(self, img: Image.Image, intensity: float = 0.4) -> Image.Image:
        """
        Add fog effect by blending with white.
        intensity: 0.0 (clear) to 1.0 (dense fog).
        """
        arr = np.array(img, dtype=np.float32)
        fog = np.ones_like(arr) * 255
        alpha = intensity * 0.7
        fogged = (1 - alpha) * arr + alpha * fog
        fogged = np.clip(fogged, 0, 255).astype(np.uint8)
        return Image.fromarray(fogged)

    def add_snow(self, img: Image.Image, intensity: float = 0.3) -> Image.Image:
        """
        Add snow effect.
        intensity: 0.0 (none) to 1.0 (blizzard).
        """
        arr = np.array(img, dtype=np.uint8)
        h, w = arr.shape[:2]

        snow_layer = np.zeros((h, w), dtype=np.uint8)
        num_flakes = int(intensity * 2000)

        for _ in range(num_flakes):
            x = np.random.randint(0, w)
            y = np.random.randint(0, h)
            size = np.random.randint(1, 4)
            snow_layer[y:y+size, x:x+size] = 255

        # Apply Gaussian blur to snow layer
        import cv2
        snow_layer = cv2.GaussianBlur(snow_layer, (5, 5), 0)

        # Blend
        snow_rgb = np.stack([snow_layer]*3, axis=-1)
        alpha = 0.4 * intensity
        blended = cv2.addWeighted(arr, 1, snow_rgb, alpha, 10)
        return Image.fromarray(blended)

    def add_sun_flare(self, img: Image.Image, intensity: float = 0.5) -> Image.Image:
        """
        Add sun flare effect (lens flare).
        intensity: 0.0 (none) to 1.0 (strong).
        """
        arr = np.array(img, dtype=np.uint8)
        h, w = arr.shape[:2]

        # Create flare gradient
        cx, cy = np.random.randint(w//4, 3*w//4), np.random.randint(0, h//2)
        radius = int(min(w, h) * 0.4 * intensity)

        overlay = Image.new("RGB", (w, h), (0, 0, 0))
        draw = ImageDraw.Draw(overlay, "RGBA")
        draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius),
                     fill=(255, 220, 100, int(80*intensity)))

        # Blur and blend
        overlay = overlay.filter(ImageFilter.GaussianBlur(radius=radius//3))
        blended = Image.blend(img, overlay, alpha=0.4*intensity)
        return blended

    def add_shadow(self, img: Image.Image, intensity: float = 0.4) -> Image.Image:
        """
        Add random shadow regions.
        intensity: 0.0 (none) to 1.0 (very dark).
        """
        arr = np.array(img, dtype=np.float32)
        h, w = arr.shape[:2]

        # Create shadow mask
        shadow_mask = np.ones((h, w), dtype=np.float32)
        num_shadows = np.random.randint(2, 5)

        for _ in range(num_shadows):
            x1 = np.random.randint(0, w//2)
            y1 = np.random.randint(0, h//2)
            x2 = x1 + np.random.randint(w//4, w//2)
            y2 = y1 + np.random.randint(h//4, h//2)
            x1, x2 = min(x1, w), min(x2, w)
            y1, y2 = min(y1, h), min(y2, h)
            shadow_mask[y1:y2, x1:x2] *= (1 - intensity * 0.6)

        # Apply shadow
        shadow_mask = np.stack([shadow_mask]*3, axis=-1)
        shadowed = arr * shadow_mask
        shadowed = np.clip(shadowed, 0, 255).astype(np.uint8)
        return Image.fromarray(shadowed)


# Fallback for cv2 import
try:
    import cv2
except ImportError:
    import numpy as np
    class cv2:
        @staticmethod
        def addWeighted(a, alpha, b, beta, gamma):
            return np.clip(a * alpha + b * beta + gamma, 0, 255).astype(np.uint8)
        @staticmethod
        def GaussianBlur(img, ksize, sigma):
            return img  # Fallback: no blur
