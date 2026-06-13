"""
Comprehensive Deep Learning & Computer Vision Augmentation Presets
32+ curated pipelines covering all mainstream CV applications
© 2026 AugmentAI
"""

# ═══════════════════════════════════════════════════════════════════
# PRESET CATALOG (for UI rendering — categorized)
# ═══════════════════════════════════════════════════════════════════

PRESET_CATALOG = {
    "Basic Processing": [
        {"id": "basic_resize", "name": "Basic Resize", "icon": "bi-aspect-ratio"},
        {"id": "basic_crop", "name": "Basic Crop", "icon": "bi-crop"},
        {"id": "normalization", "name": "Normalization", "icon": "bi-sliders"},
    ],
    "Geometric": [
        {"id": "geometric_standard", "name": "Standard Geometric", "icon": "bi-arrows-angle-expand"},
        {"id": "geometric_heavy", "name": "Heavy Geometric", "icon": "bi-arrow-repeat"},
    ],
    "Color": [
        {"id": "color_standard", "name": "Standard Color", "icon": "bi-palette"},
        {"id": "color_jitter", "name": "Color Jitter", "icon": "bi-brightness-high"},
    ],
    "Noise & Blur": [
        {"id": "noise_light", "name": "Light Noise", "icon": "bi-reception-2"},
        {"id": "noise_heavy", "name": "Heavy Noise", "icon": "bi-reception-4"},
        {"id": "blur_set", "name": "Blur Set", "icon": "bi-circle-half"},
    ],
    "Weather": [
        {"id": "weather_rain", "name": "Rain Simulation", "icon": "bi-cloud-rain"},
        {"id": "weather_fog", "name": "Fog Simulation", "icon": "bi-cloud-fog"},
        {"id": "weather_snow", "name": "Snow Simulation", "icon": "bi-snow"},
        {"id": "weather_mixed", "name": "Mixed Weather", "icon": "bi-cloud-lightning"},
    ],
    "Occlusion": [
        {"id": "occlusion_cutout", "name": "Cutout", "icon": "bi-square"},
        {"id": "occlusion_erasing", "name": "Random Erasing", "icon": "bi-eraser"},
        {"id": "occlusion_grid", "name": "Grid Mask", "icon": "bi-grid-3x3"},
    ],
    "Classification": [
        {"id": "classification", "name": "Image Classification", "icon": "bi-tag"},
        {"id": "classification_advanced", "name": "Advanced Classification", "icon": "bi-tags"},
    ],
    "Detection": [
        {"id": "object_detection", "name": "Object Detection", "icon": "bi-bounding-box"},
        {"id": "yolo_detection", "name": "YOLO Detection", "icon": "bi-box-seam"},
    ],
    "Segmentation": [
        {"id": "semantic_segmentation", "name": "Semantic Segmentation", "icon": "bi-grid"},
        {"id": "instance_segmentation", "name": "Instance Segmentation", "icon": "bi-grid-1x2"},
    ],
    "OCR & Documents": [
        {"id": "ocr_general", "name": "OCR General", "icon": "bi-fonts"},
        {"id": "document_scan", "name": "Document Scan", "icon": "bi-file-earmark-text"},
        {"id": "invoice_processing", "name": "Invoice Processing", "icon": "bi-receipt"},
        {"id": "handwritten_text", "name": "Handwritten Text", "icon": "bi-pencil"},
    ],
    "Number Plate (ANPR)": [
        {"id": "number_plate_detection", "name": "Plate Detection", "icon": "bi-car-front"},
        {"id": "number_plate_ocr", "name": "Plate OCR", "icon": "bi-123"},
    ],
    "Face & Pose": [
        {"id": "face_recognition", "name": "Face Recognition", "icon": "bi-person-bounding-box"},
        {"id": "face_detection", "name": "Face Detection", "icon": "bi-person-square"},
        {"id": "pose_estimation", "name": "Pose Estimation", "icon": "bi-person-arms-up"},
        {"id": "keypoint_detection", "name": "Keypoint Detection", "icon": "bi-dot"},
    ],
    "Medical Imaging": [
        {"id": "medical_imaging", "name": "Medical Imaging", "icon": "bi-heart-pulse"},
        {"id": "xray_ct", "name": "X-Ray / CT Scan", "icon": "bi-x-lg"},
        {"id": "mri_analysis", "name": "MRI Analysis", "icon": "bi-capsule"},
        {"id": "skin_lesion", "name": "Skin Lesion", "icon": "bi-circle-half"},
        {"id": "retinal", "name": "Retinal Imaging", "icon": "bi-eye"},
    ],
    "Satellite & Drone": [
        {"id": "satellite", "name": "Satellite / Remote Sensing", "icon": "bi-globe-americas"},
        {"id": "drone_vision", "name": "Drone Vision", "icon": "bi-cloud-arrow-up"},
        {"id": "land_cover", "name": "Land Cover Mapping", "icon": "bi-map"},
    ],
    "Autonomous Driving": [
        {"id": "autonomous_driving", "name": "Autonomous Driving", "icon": "bi-car-front-fill"},
        {"id": "traffic_sign", "name": "Traffic Sign", "icon": "bi-sign-stop"},
        {"id": "lane_detection", "name": "Lane Detection", "icon": "bi-distribute-horizontal"},
    ],
    "Industrial": [
        {"id": "defect_detection", "name": "Defect Detection", "icon": "bi-tools"},
        {"id": "quality_control", "name": "Quality Control", "icon": "bi-shield-check"},
    ],
    "Advanced DL": [
        {"id": "self_supervised", "name": "Self-Supervised Learning", "icon": "bi-link-45deg"},
        {"id": "contrastive_learning", "name": "Contrastive Learning", "icon": "bi-stack"},
        {"id": "gan_training", "name": "GAN Training", "icon": "bi-bezier"},
        {"id": "image_restoration", "name": "Image Restoration", "icon": "bi-bandaid"},
    ],
    "Video & Tracking": [
        {"id": "video_analysis", "name": "Video Analysis", "icon": "bi-film"},
        {"id": "object_tracking", "name": "Object Tracking", "icon": "bi-radar"},
        {"id": "action_recognition", "name": "Action Recognition", "icon": "bi-person-walking"},
    ],
    "Specialty": [
        {"id": "low_light", "name": "Low-Light Enhancement", "icon": "bi-moon-stars"},
        {"id": "synthetic_data", "name": "Synthetic Data Generation", "icon": "bi-cpu"},
        {"id": "hyperspectral", "name": "Hyperspectral Imaging", "icon": "bi-rainbow"},
    ],
}

# ═══════════════════════════════════════════════════════════════════
# PRESET AUGMENTATION DEFINITIONS
# ═══════════════════════════════════════════════════════════════════

PRESETS = {
    # ── BASIC PROCESSING ─────────────────────────────────────────────
    "basic_resize": {
        "resize": {"width": 224, "height": 224},
    },
    "basic_crop": {
        "center_crop": {"scale": 0.9},
    },
    "normalization": {
        "brightness": {"factor": 1.0},
        "contrast": {"factor": 1.0},
    },

    # ── GEOMETRIC ─────────────────────────────────────────────────────
    "geometric_standard": {
        "horizontal_flip": {},
        "rotation": {"angle": 15},
        "translation": {"tx": 0.1, "ty": 0.1},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
    },
    "geometric_heavy": {
        "horizontal_flip": {},
        "vertical_flip": {},
        "rotation": {"angle": 45},
        "shearing": {"shear": 0.2},
        "perspective": {"distortion": 0.2},
    },

    # ── COLOR ─────────────────────────────────────────────────────────
    "color_standard": {
        "brightness": {"factor": 1.2},
        "contrast": {"factor": 1.2},
        "saturation": {"factor": 1.2},
    },
    "color_jitter": {
        "brightness": {"factor": 1.3},
        "contrast": {"factor": 1.3},
        "saturation": {"factor": 1.3},
        "hue_shift": {"shift": 20},
    },

    # ── NOISE & BLUR ──────────────────────────────────────────────────
    "noise_light": {
        "gaussian_noise": {"std": 10},
    },
    "noise_heavy": {
        "gaussian_noise": {"std": 30},
        "salt_pepper": {"amount": 0.03},
    },
    "blur_set": {
        "gaussian_blur": {"kernel": 5},
        "motion_blur": {"kernel": 9},
    },

    # ── WEATHER ───────────────────────────────────────────────────────
    "weather_rain": {
        "rain": {"intensity": 0.4},
        "brightness": {"factor": 0.9},
    },
    "weather_fog": {
        "fog": {"intensity": 0.5},
        "contrast": {"factor": 0.85},
    },
    "weather_snow": {
        "snow": {"intensity": 0.4},
        "brightness": {"factor": 1.15},
    },
    "weather_mixed": {
        "rain": {"intensity": 0.3},
        "fog": {"intensity": 0.2},
        "brightness": {"factor": 0.95},
    },

    # ── OCCLUSION ─────────────────────────────────────────────────────
    "occlusion_cutout": {
        "cutout": {"num_holes": 8, "hole_size": 32},
    },
    "occlusion_erasing": {
        "random_erasing": {"probability": 0.5},
    },
    "occlusion_grid": {
        "cutout": {"num_holes": 16, "hole_size": 24},
    },

    # ── CLASSIFICATION ────────────────────────────────────────────────
    "classification": {
        "horizontal_flip": {},
        "rotation": {"angle": 15},
        "brightness": {"factor": 1.2},
        "contrast": {"factor": 1.1},
        "random_crop": {"scale": 0.85},
    },
    "classification_advanced": {
        "horizontal_flip": {},
        "rotation": {"angle": 20},
        "brightness": {"factor": 1.3},
        "contrast": {"factor": 1.2},
        "random_crop": {"scale": 0.8},
        "cutout": {"num_holes": 4, "hole_size": 32},
        "gaussian_noise": {"std": 10},
    },

    # ── OBJECT DETECTION ──────────────────────────────────────────────
    "object_detection": {
        "horizontal_flip": {},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "translation": {"tx": 0.05, "ty": 0.05},
        "brightness": {"factor": 1.1},
        "gaussian_noise": {"std": 10},
    },
    "yolo_detection": {
        "horizontal_flip": {},
        "scaling": {"scale_x": 1.15, "scale_y": 1.15},
        "rotation": {"angle": 10},
        "brightness": {"factor": 1.2},
        "saturation": {"factor": 1.2},
        "hue_shift": {"shift": 10},
    },

    # ── SEGMENTATION ──────────────────────────────────────────────────
    "semantic_segmentation": {
        "random_crop": {"scale": 0.9},
        "rotation": {"angle": 15},
        "horizontal_flip": {},
        "elastic": {"alpha": 30, "sigma": 4},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "brightness": {"factor": 1.1},
    },
    "instance_segmentation": {
        "random_crop": {"scale": 0.85},
        "horizontal_flip": {},
        "rotation": {"angle": 20},
        "perspective": {"distortion": 0.1},
        "brightness": {"factor": 1.15},
    },

    # ── OCR & DOCUMENTS ───────────────────────────────────────────────
    "ocr_general": {
        "rotation": {"angle": 5},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.2},
        "gaussian_noise": {"std": 8},
        "perspective": {"distortion": 0.05},
    },
    "document_scan": {
        "shearing": {"shear": 0.08},
        "perspective": {"distortion": 0.08},
        "contrast": {"factor": 1.4},
        "brightness": {"factor": 0.95},
        "gaussian_noise": {"std": 5},
    },
    "invoice_processing": {
        "rotation": {"angle": 3},
        "perspective": {"distortion": 0.05},
        "brightness": {"factor": 1.05},
        "contrast": {"factor": 1.3},
        "sharpen": {"strength": 1.3},
    },
    "handwritten_text": {
        "rotation": {"angle": 8},
        "elastic": {"alpha": 15, "sigma": 3},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.2},
    },

    # ── NUMBER PLATE (ANPR) ───────────────────────────────────────────
    "number_plate_detection": {
        "perspective": {"distortion": 0.12},
        "rotation": {"angle": 6},
        "motion_blur": {"kernel": 7},
        "gaussian_noise": {"std": 12},
        "brightness": {"factor": 0.85},
        "contrast": {"factor": 1.3},
    },
    "number_plate_ocr": {
        "rotation": {"angle": 4},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.4},
        "motion_blur": {"kernel": 5},
        "gaussian_noise": {"std": 8},
        "perspective": {"distortion": 0.08},
    },

    # ── FACE & POSE ───────────────────────────────────────────────────
    "face_recognition": {
        "horizontal_flip": {},
        "rotation": {"angle": 10},
        "brightness": {"factor": 1.15},
        "contrast": {"factor": 1.1},
        "gaussian_noise": {"std": 8},
        "auto_crop": {"pad_fraction": 0.05},
    },
    "face_detection": {
        "horizontal_flip": {},
        "rotation": {"angle": 12},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "brightness": {"factor": 1.2},
    },
    "pose_estimation": {
        "rotation": {"angle": 15},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "horizontal_flip": {},
        "brightness": {"factor": 1.1},
    },
    "keypoint_detection": {
        "rotation": {"angle": 10},
        "translation": {"tx": 0.05, "ty": 0.05},
        "scaling": {"scale_x": 1.05, "scale_y": 1.05},
    },

    # ── MEDICAL IMAGING ───────────────────────────────────────────────
    "medical_imaging": {
        "rotation": {"angle": 10},
        "clahe": {"clip_limit": 2.0},
        "gaussian_blur": {"kernel": 3},
        "elastic": {"alpha": 30, "sigma": 4},
        "brightness": {"factor": 1.05},
    },
    "xray_ct": {
        "rotation": {"angle": 8},
        "clahe": {"clip_limit": 2.5},
        "elastic": {"alpha": 20, "sigma": 3},
        "brightness": {"factor": 1.08},
        "contrast": {"factor": 1.15},
    },
    "mri_analysis": {
        "rotation": {"angle": 12},
        "elastic": {"alpha": 40, "sigma": 5},
        "gaussian_noise": {"std": 8},
        "brightness": {"factor": 1.05},
    },
    "skin_lesion": {
        "rotation": {"angle": 45},
        "horizontal_flip": {},
        "vertical_flip": {},
        "elastic": {"alpha": 20, "sigma": 4},
        "clahe": {"clip_limit": 2.5},
        "brightness": {"factor": 1.05},
    },
    "retinal": {
        "horizontal_flip": {},
        "rotation": {"angle": 20},
        "clahe": {"clip_limit": 3.0},
        "elastic": {"alpha": 25, "sigma": 5},
        "gaussian_blur": {"kernel": 3},
    },

    # ── SATELLITE & DRONE ─────────────────────────────────────────────
    "satellite": {
        "rotation": {"angle": 90},
        "vertical_flip": {},
        "horizontal_flip": {},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "clahe": {"clip_limit": 1.5},
    },
    "drone_vision": {
        "rotation": {"angle": 30},
        "fog": {"intensity": 0.2},
        "motion_blur": {"kernel": 7},
        "brightness": {"factor": 1.1},
    },
    "land_cover": {
        "rotation": {"angle": 45},
        "horizontal_flip": {},
        "vertical_flip": {},
        "brightness": {"factor": 1.1},
        "saturation": {"factor": 1.15},
    },

    # ── AUTONOMOUS DRIVING ────────────────────────────────────────────
    "autonomous_driving": {
        "rain": {"intensity": 0.3},
        "fog": {"intensity": 0.2},
        "motion_blur": {"kernel": 9},
        "sun_flare": {"intensity": 0.4},
        "shadow": {"intensity": 0.3},
        "brightness": {"factor": 0.9},
    },
    "traffic_sign": {
        "rotation": {"angle": 12},
        "perspective": {"distortion": 0.1},
        "gaussian_noise": {"std": 10},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.2},
    },
    "lane_detection": {
        "rotation": {"angle": 5},
        "perspective": {"distortion": 0.08},
        "brightness": {"factor": 1.1},
        "shadow": {"intensity": 0.2},
    },

    # ── INDUSTRIAL ────────────────────────────────────────────────────
    "defect_detection": {
        "rotation": {"angle": 15},
        "gaussian_noise": {"std": 12},
        "brightness": {"factor": 1.2},
        "contrast": {"factor": 1.3},
        "sharpen": {"strength": 1.5},
    },
    "quality_control": {
        "rotation": {"angle": 10},
        "brightness": {"factor": 1.15},
        "contrast": {"factor": 1.25},
        "clahe": {"clip_limit": 2.0},
    },

    # ── ADVANCED DL ───────────────────────────────────────────────────
    "self_supervised": {
        "random_crop": {"scale": 0.85},
        "horizontal_flip": {},
        "brightness": {"factor": 1.3},
        "contrast": {"factor": 1.3},
        "saturation": {"factor": 1.3},
        "gaussian_blur": {"kernel": 7},
        "hue_shift": {"shift": 20},
    },
    "contrastive_learning": {
        "random_crop": {"scale": 0.8},
        "horizontal_flip": {},
        "brightness": {"factor": 1.3},
        "contrast": {"factor": 1.3},
        "gaussian_blur": {"kernel": 9},
        "grayscale": {},
    },
    "gan_training": {
        "random_crop": {"scale": 0.9},
        "horizontal_flip": {},
        "scaling": {"scale_x": 1.05, "scale_y": 1.05},
        "brightness": {"factor": 1.1},
        "gaussian_noise": {"std": 5},
    },
    "image_restoration": {
        "gaussian_blur": {"kernel": 7},
        "gaussian_noise": {"std": 20},
        "brightness": {"factor": 0.85},
        "contrast": {"factor": 0.9},
    },

    # ── VIDEO & TRACKING ──────────────────────────────────────────────
    "video_analysis": {
        "motion_blur": {"kernel": 11},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.1},
    },
    "object_tracking": {
        "motion_blur": {"kernel": 9},
        "scaling": {"scale_x": 1.1, "scale_y": 1.1},
        "brightness": {"factor": 1.1},
    },
    "action_recognition": {
        "random_crop": {"scale": 0.9},
        "horizontal_flip": {},
        "motion_blur": {"kernel": 7},
    },

    # ── SPECIALTY ─────────────────────────────────────────────────────
    "low_light": {
        "clahe": {"clip_limit": 4.0},
        "brightness": {"factor": 1.35},
        "contrast": {"factor": 1.2},
        "gaussian_noise": {"std": 15},
    },
    "synthetic_data": {
        "rotation": {"angle": 20},
        "perspective": {"distortion": 0.15},
        "brightness": {"factor": 1.2},
        "cutout": {"num_holes": 6, "hole_size": 40},
    },
    "hyperspectral": {
        "gaussian_noise": {"std": 8},
        "brightness": {"factor": 1.1},
        "contrast": {"factor": 1.1},
    },
}
