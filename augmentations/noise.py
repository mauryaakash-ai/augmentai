"""
Noise and blur augmentation operations.
All methods accept and return PIL Images.
"""
import numpy as np
from PIL import Image, ImageFilter


class NoiseAugmentor:
    """Collection of noise-injection and blurring transformations."""

    # ------------------------------------------------------------------
    # Gaussian noise
    # ------------------------------------------------------------------

    def gaussian_noise(self, img: Image.Image, std: float = 25.0) -> Image.Image:
        """
        Add Gaussian (normal) noise to the image.
        std – standard deviation of the noise (0-255 scale).
        """
        arr = np.array(img, dtype=np.float32)
        noise = np.random.normal(0, std, arr.shape)
        noisy = np.clip(arr + noise, 0, 255).astype(np.uint8)
        return Image.fromarray(noisy)

    # ------------------------------------------------------------------
    # Salt-and-pepper noise
    # ------------------------------------------------------------------

    def salt_and_pepper(self, img: Image.Image, amount: float = 0.02) -> Image.Image:
        """
        Randomly set pixels to black (pepper) or white (salt).
        amount – fraction of pixels to corrupt (0-1).
        """
        arr = np.array(img, dtype=np.uint8).copy()
        total_pixels = arr.shape[0] * arr.shape[1]
        num_corrupt = int(amount * total_pixels)

        # Salt (white)
        salt_coords = [
            np.random.randint(0, i - 1, num_corrupt // 2) for i in arr.shape[:2]
        ]
        arr[salt_coords[0], salt_coords[1]] = 255

        # Pepper (black)
        pepper_coords = [
            np.random.randint(0, i - 1, num_corrupt // 2) for i in arr.shape[:2]
        ]
        arr[pepper_coords[0], pepper_coords[1]] = 0

        return Image.fromarray(arr)

    # ------------------------------------------------------------------
    # Gaussian blur
    # ------------------------------------------------------------------

    def gaussian_blur(self, img: Image.Image, kernel: int = 5) -> Image.Image:
        """
        Apply Gaussian blur.
        kernel – blur radius (higher = more blurry).
        """
        # PIL's GaussianBlur radius = sigma
        radius = max(1, kernel // 2)
        return img.filter(ImageFilter.GaussianBlur(radius=radius))

    # ------------------------------------------------------------------
    # Motion blur
    # ------------------------------------------------------------------

    def median_blur(self, img: Image.Image, kernel: int = 5) -> Image.Image:
        """
        Apply median blur (good for salt-and-pepper noise removal).
        kernel – kernel size (must be odd).
        """
        kernel = max(3, kernel | 1)
        return img.filter(ImageFilter.MedianFilter(size=kernel))

    def sharpen(self, img: Image.Image, strength: float = 1.5) -> Image.Image:
        """
        Sharpen the image.
        strength – sharpening factor (1.0 = no change, >1.0 = sharper).
        """
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Sharpness(img)
        return enhancer.enhance(strength)

    def motion_blur(self, img: Image.Image, kernel: int = 15) -> Image.Image:
        """
        Simulate horizontal motion blur.
        kernel – size of the motion blur kernel (must be odd, >= 3).
        """
        import cv2

        kernel = max(3, kernel | 1)  # ensure odd
        k = np.zeros((kernel, kernel))
        k[kernel // 2, :] = 1.0 / kernel  # horizontal line

        arr = np.array(img, dtype=np.uint8)
        blurred = cv2.filter2D(arr, -1, k)
        return Image.fromarray(blurred)
