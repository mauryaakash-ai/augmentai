"""
Advanced augmentation operations.
All methods accept and return PIL Images.
"""
import numpy as np
from PIL import Image


class AdvancedAugmentor:
    """Advanced image augmentations including erasing, perspective, elastic, and CLAHE."""

    # ------------------------------------------------------------------
    # Random erasing
    # ------------------------------------------------------------------

    def random_erasing(
        self,
        img: Image.Image,
        probability: float = 0.5,
        sl: float = 0.02,
        sh: float = 0.4,
        r1: float = 0.3,
    ) -> Image.Image:
        """
        Randomly erase a rectangular patch.
        probability – chance of applying the operation.
        sl, sh      – min/max fraction of erased area relative to image.
        r1          – min aspect ratio of the erased region.
        """
        if np.random.random() > probability:
            return img

        arr = np.array(img, dtype=np.uint8).copy()
        h, w = arr.shape[:2]
        img_area = h * w

        for _ in range(100):  # max attempts
            erase_area = np.random.uniform(sl, sh) * img_area
            aspect = np.random.uniform(r1, 1.0 / r1)
            erase_h = int(np.sqrt(erase_area * aspect))
            erase_w = int(np.sqrt(erase_area / aspect))

            if erase_h < h and erase_w < w:
                x = np.random.randint(0, w - erase_w)
                y = np.random.randint(0, h - erase_h)
                # Fill with random noise
                arr[y : y + erase_h, x : x + erase_w] = np.random.randint(
                    0, 255, (erase_h, erase_w, arr.shape[2]), dtype=np.uint8
                )
                break

        return Image.fromarray(arr)

    # ------------------------------------------------------------------
    # Cutout
    # ------------------------------------------------------------------

    def cutout(
        self,
        img: Image.Image,
        num_holes: int = 4,
        hole_size: int = 32,
    ) -> Image.Image:
        """
        Apply Cutout regularisation – zero out *num_holes* square patches.
        hole_size – side length of each square hole.
        """
        arr = np.array(img, dtype=np.uint8).copy()
        h, w = arr.shape[:2]

        for _ in range(num_holes):
            cx = np.random.randint(0, w)
            cy = np.random.randint(0, h)
            x1 = max(0, cx - hole_size // 2)
            x2 = min(w, cx + hole_size // 2)
            y1 = max(0, cy - hole_size // 2)
            y2 = min(h, cy + hole_size // 2)
            arr[y1:y2, x1:x2] = 0  # fill with black

        return Image.fromarray(arr)

    # ------------------------------------------------------------------
    # Perspective transform
    # ------------------------------------------------------------------

    def perspective_transform(
        self, img: Image.Image, distortion: float = 0.2
    ) -> Image.Image:
        """
        Apply a random four-point perspective warp.
        distortion – maximum corner displacement as fraction of image size.
        """
        import cv2

        arr = np.array(img, dtype=np.uint8)
        h, w = arr.shape[:2]
        d_w = int(w * distortion)
        d_h = int(h * distortion)

        src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        dst = np.float32(
            [
                [np.random.randint(0, d_w), np.random.randint(0, d_h)],
                [w - np.random.randint(0, d_w), np.random.randint(0, d_h)],
                [w - np.random.randint(0, d_w), h - np.random.randint(0, d_h)],
                [np.random.randint(0, d_w), h - np.random.randint(0, d_h)],
            ]
        )
        M = cv2.getPerspectiveTransform(src, dst)
        warped = cv2.warpPerspective(arr, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return Image.fromarray(warped)

    # ------------------------------------------------------------------
    # Elastic transformation
    # ------------------------------------------------------------------

    def elastic_transform(
        self,
        img: Image.Image,
        alpha: float = 50.0,
        sigma: float = 5.0,
    ) -> Image.Image:
        """
        Apply elastic deformation (Simard et al. 2003).
        alpha – intensity of deformation.
        sigma – smoothness of the deformation field.
        """
        import cv2

        arr = np.array(img, dtype=np.float32)
        h, w = arr.shape[:2]

        dx = np.random.rand(h, w).astype(np.float32) * 2 - 1
        dy = np.random.rand(h, w).astype(np.float32) * 2 - 1

        dx = cv2.GaussianBlur(dx, (0, 0), sigma) * alpha
        dy = cv2.GaussianBlur(dy, (0, 0), sigma) * alpha

        x, y = np.meshgrid(np.arange(w), np.arange(h))
        map_x = (x + dx).astype(np.float32)
        map_y = (y + dy).astype(np.float32)

        distorted = cv2.remap(
            arr, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT
        )
        return Image.fromarray(distorted.astype(np.uint8))

    # ------------------------------------------------------------------
    # CLAHE enhancement
    # ------------------------------------------------------------------

    def clahe(self, img: Image.Image, clip_limit: float = 2.0) -> Image.Image:
        """
        Apply Contrast Limited Adaptive Histogram Equalisation (CLAHE).
        clip_limit – threshold for contrast limiting.
        """
        import cv2

        arr = np.array(img, dtype=np.uint8)

        # Work in LAB colour space so only luminance is affected
        lab = cv2.cvtColor(arr, cv2.COLOR_RGB2LAB)
        l_channel, a, b = cv2.split(lab)

        clahe_obj = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8))
        cl = clahe_obj.apply(l_channel)

        merged = cv2.merge((cl, a, b))
        rgb = cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)
        return Image.fromarray(rgb)
