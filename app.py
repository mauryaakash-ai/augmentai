"""
AugmentAI — Professional Computer Vision Data Augmentation Platform
Comprehensive augmentation presets for Deep Learning & CV applications
Version 2.0 © 2026
"""
import os
import io
import time
import json
import uuid
import base64
import zipfile
import threading
import concurrent.futures
from datetime import datetime

from flask import Flask, render_template, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from config import config

# ═══════════════════════════════════════════════════════════════════
# App Initialization
# ═══════════════════════════════════════════════════════════════════
app = Flask(__name__)
app.config.from_object(config["default"])
db = SQLAlchemy(app)

os.makedirs(app.config["UPLOAD_FOLDER"],    exist_ok=True)
os.makedirs(app.config["AUGMENTED_FOLDER"], exist_ok=True)
os.makedirs(app.config["LABELED_FOLDER"],   exist_ok=True)

# ═══════════════════════════════════════════════════════════════════
# Module Imports
# ═══════════════════════════════════════════════════════════════════
from augmentations.geometric import GeometricAugmentor
from augmentations.color     import ColorAugmentor
from augmentations.noise     import NoiseAugmentor
from augmentations.advanced  import AdvancedAugmentor
from augmentations.weather   import WeatherAugmentor
from utils.file_handler      import FileHandler
from utils.zip_generator     import ZipGenerator
from utils.label_generator   import LabelGenerator

# ═══════════════════════════════════════════════════════════════════
# Database Models
# ═══════════════════════════════════════════════════════════════════

class AugmentationSession(db.Model):
    __tablename__ = "augmentation_sessions"
    id                    = db.Column(db.Integer,     primary_key=True)
    session_id            = db.Column(db.String(36),  unique=True, nullable=False)
    original_filename     = db.Column(db.String(255), nullable=False)
    augmentations_applied = db.Column(db.Text,        nullable=False)
    num_copies            = db.Column(db.Integer,     nullable=False)
    processing_time       = db.Column(db.Float,       nullable=False)
    created_at            = db.Column(db.DateTime,    default=datetime.utcnow)
    output_files          = db.Column(db.Text,        nullable=False)
    preset_name           = db.Column(db.String(100))


class LabeledImage(db.Model):
    __tablename__ = "labeled_images"
    id            = db.Column(db.Integer,     primary_key=True)
    filename      = db.Column(db.String(255), nullable=False)
    label_data    = db.Column(db.Text,        nullable=False)  # JSON: boxes, classes, etc
    labeled_by    = db.Column(db.String(100))
    created_at    = db.Column(db.DateTime,    default=datetime.utcnow)


with app.app_context():
    db.create_all()

# ═══════════════════════════════════════════════════════════════════
# Helper Utilities
# ═══════════════════════════════════════════════════════════════════
file_handler   = FileHandler(app.config)
zip_generator  = ZipGenerator(app.config["AUGMENTED_FOLDER"])
label_generator = LabelGenerator(app.config)


def _allowed_image(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in app.config["ALLOWED_EXTENSIONS"]


def _save_pil_to_folder(pil_img, filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    unique = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(app.config["UPLOAD_FOLDER"], unique)
    # quality=85 is fast and visually identical for dataset use
    if ext in (".jpg", ".jpeg"):
        pil_img.save(path, format="JPEG", quality=85, optimize=False)
    else:
        pil_img.save(path, optimize=False)
    return unique


def _process_zip_entry(args: tuple):
    """
    Thread-safe worker: decode one image from a ZIP entry and save it.
    Returns a result dict (with 'error' key on failure, or None for skipped).
    """
    entry, img_bytes, upload_folder, allowed_exts = args
    e_ext = entry.rsplit(".", 1)[-1].lower() if "." in entry else ""
    if e_ext not in allowed_exts:
        return None
    try:
        from PIL import Image as PILImage
        pil_img = PILImage.open(io.BytesIO(img_bytes))
        # Avoid slow full-decompress for metadata only
        if pil_img.mode not in ("RGB", "L"):
            pil_img = pil_img.convert("RGB")
        w, h = pil_img.size
        base_name = os.path.basename(entry)
        ext = os.path.splitext(base_name)[1].lower() or ".jpg"
        unique = f"{uuid.uuid4().hex}{ext}"
        path = os.path.join(upload_folder, unique)
        if ext in (".jpg", ".jpeg"):
            pil_img.save(path, format="JPEG", quality=85, optimize=False)
        else:
            pil_img.save(path, optimize=False)
        return {
            "original_name": base_name,
            "saved_name":    unique,
            "size_bytes":    len(img_bytes),
            "width":  w,
            "height": h,
            "mode":   pil_img.mode,
            "format": ext.upper().strip("."),
            "url":    f"/static/uploads/originals/{unique}",
            "from_zip": True,
        }
    except Exception as ex:
        return {"error": f"{entry}: {ex}"}


# ═══════════════════════════════════════════════════════════════════
# Routes — Pages
# ═══════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/results")
def results():
    session_id = request.args.get("session_id", "")
    return render_template("results.html", session_id=session_id)


@app.route("/labeling")
def labeling():
    return render_template("labeling.html")


# ═══════════════════════════════════════════════════════════════════
# API — Upload (Images / ZIP)
# ═══════════════════════════════════════════════════════════════════

@app.route("/upload", methods=["POST"])
def upload():
    if "files" not in request.files:
        return jsonify({"error": "No files provided"}), 400

    uploaded = []
    errors   = []

    for f in request.files.getlist("files"):
        if not f.filename:
            continue

        ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""

        # ── ZIP — parallel extraction ──────────────────────────────
        if ext == "zip":
            try:
                zf = zipfile.ZipFile(io.BytesIO(f.read()))

                # Pre-read all valid entries into memory so ZipFile can close
                entries = []
                for entry in zf.namelist():
                    if entry.endswith("/") or os.path.basename(entry).startswith("."):
                        continue
                    e_ext = entry.rsplit(".", 1)[-1].lower() if "." in entry else ""
                    if e_ext not in app.config["ALLOWED_EXTENSIONS"]:
                        continue
                    try:
                        entries.append((entry, zf.read(entry),
                                        app.config["UPLOAD_FOLDER"],
                                        app.config["ALLOWED_EXTENSIONS"]))
                    except Exception:
                        pass
                zf.close()

                if not entries:
                    errors.append(f"{f.filename}: no valid images inside ZIP")
                    continue

                # Process in parallel threads (I/O bound — threads work well)
                max_w = min(8, (os.cpu_count() or 2) + 2)
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as pool:
                    results = list(pool.map(_process_zip_entry, entries))

                for res in results:
                    if res is None:
                        continue
                    if "error" in res:
                        errors.append(res["error"])
                    else:
                        uploaded.append(res)

            except zipfile.BadZipFile:
                errors.append(f"{f.filename}: not a valid ZIP")
            except Exception as ex:
                errors.append(f"{f.filename}: {ex}")

        # ── Regular image ──────────────────────────────────────────
        elif _allowed_image(f.filename):
            result = file_handler.save_upload(f)
            if result:
                uploaded.append(result)
            else:
                errors.append(f"{f.filename}: could not be saved")
        else:
            errors.append(f"{f.filename}: unsupported format")

    if not uploaded:
        return jsonify({"error": "No valid images", "details": errors}), 400

    return jsonify({"uploaded": uploaded, "errors": errors}), 200


# ═══════════════════════════════════════════════════════════════════
# API — Augment
# ═══════════════════════════════════════════════════════════════════

@app.route("/augment", methods=["POST"])
def augment():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    filename = data.get("filename", "").strip()
    augmentations = data.get("augmentations", {})
    num_copies = int(data.get("num_copies", app.config["DEFAULT_COPIES"]))
    preset = data.get("preset") or None

    if not filename:
        return jsonify({"error": "filename is required"}), 400

    original_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if not os.path.exists(original_path):
        return jsonify({"error": "Original file not found"}), 404

    num_copies = max(1, min(num_copies, app.config["MAX_COPIES"]))
    if preset:
        augmentations = get_preset_augmentations(preset)

    session_id = str(uuid.uuid4())
    start_time = time.time()
    output_files = []

    try:
        base_name = os.path.splitext(filename)[0]
        ext = os.path.splitext(filename)[1].lower() or ".jpg"

        for i in range(1, num_copies + 1):
            aug_filename = f"{base_name}_aug_{i}{ext}"
            aug_path = os.path.join(app.config["AUGMENTED_FOLDER"], aug_filename)
            aug_result = apply_augmentations(original_path, augmentations)
            aug_result.save(aug_path, quality=95)
            output_files.append(aug_filename)

    except Exception as exc:
        return jsonify({"error": f"Augmentation failed: {exc}"}), 500

    processing_time = round(time.time() - start_time, 3)

    db.session.add(AugmentationSession(
        session_id=session_id,
        original_filename=filename,
        augmentations_applied=json.dumps(list(augmentations.keys())),
        num_copies=num_copies,
        processing_time=processing_time,
        output_files=json.dumps(output_files),
        preset_name=preset,
    ))
    db.session.commit()

    return jsonify({
        "session_id": session_id,
        "output_files": output_files,
        "processing_time": processing_time,
        "num_generated": len(output_files),
    }), 200


# ═══════════════════════════════════════════════════════════════════
# API — Preview
# ═══════════════════════════════════════════════════════════════════

@app.route("/preview", methods=["POST"])
def preview():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    filename = data.get("filename", "").strip()
    augmentations = data.get("augmentations", {})

    if not filename:
        return jsonify({"error": "filename is required"}), 400

    original_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if not os.path.exists(original_path):
        return jsonify({"error": "Original file not found"}), 404

    try:
        aug_img = apply_augmentations(original_path, augmentations)
        buf = io.BytesIO()
        aug_img.save(buf, format="JPEG", quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return jsonify({"preview": f"data:image/jpeg;base64,{b64}"}), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ═══════════════════════════════════════════════════════════════════
# API — Download
# ═══════════════════════════════════════════════════════════════════

@app.route("/download/<filename>")
def download_file(filename):
    safe = secure_filename(filename)
    path = os.path.join(app.config["AUGMENTED_FOLDER"], safe)
    if not os.path.exists(path):
        return jsonify({"error": "File not found"}), 404
    return send_file(path, as_attachment=True, download_name=safe)


@app.route("/download-zip")
def download_zip():
    session_id = request.args.get("session_id", "")
    if not session_id:
        return jsonify({"error": "session_id is required"}), 400

    record = AugmentationSession.query.filter_by(session_id=session_id).first()
    if not record:
        return jsonify({"error": "Session not found"}), 404

    output_files = json.loads(record.output_files)
    zip_path = zip_generator.create_zip(output_files, session_id)
    if not zip_path:
        return jsonify({"error": "ZIP creation failed"}), 500

    return send_file(
        zip_path,
        as_attachment=True,
        download_name=f"augmented_{session_id[:8]}.zip",
        mimetype="application/zip",
    )


@app.route("/download-report")
def download_report():
    session_id = request.args.get("session_id", "")
    record = AugmentationSession.query.filter_by(session_id=session_id).first()
    if not record:
        return jsonify({"error": "Session not found"}), 404

    report = {
        "session_id": record.session_id,
        "original_filename": record.original_filename,
        "augmentations_applied": json.loads(record.augmentations_applied),
        "num_copies": record.num_copies,
        "processing_time_sec": record.processing_time,
        "created_at": record.created_at.isoformat(),
        "output_files": json.loads(record.output_files),
        "preset_name": record.preset_name,
    }
    buf = io.BytesIO(json.dumps(report, indent=2).encode("utf-8"))
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f"report_{session_id[:8]}.json",
        mimetype="application/json",
    )


# ═══════════════════════════════════════════════════════════════════
# API — History / Stats / Session
# ═══════════════════════════════════════════════════════════════════

@app.route("/history")
def history():
    records = (
        AugmentationSession.query
        .order_by(AugmentationSession.created_at.desc())
        .limit(50).all()
    )
    return jsonify([{
        "session_id": r.session_id,
        "original_filename": r.original_filename,
        "augmentations_applied": json.loads(r.augmentations_applied),
        "num_copies": r.num_copies,
        "processing_time": r.processing_time,
        "created_at": r.created_at.isoformat(),
        "num_files": len(json.loads(r.output_files)),
        "preset_name": r.preset_name,
    } for r in records]), 200


@app.route("/stats")
def stats():
    all_records = AugmentationSession.query.all()
    total_generated = sum(len(json.loads(r.output_files)) for r in all_records)
    total_originals = len(set(r.original_filename for r in all_records))
    avg_time = (
        sum(r.processing_time for r in all_records) / len(all_records)
        if all_records else 0
    )
    return jsonify({
        "total_sessions": len(all_records),
        "total_originals_uploaded": total_originals,
        "total_images_generated": total_generated,
        "average_processing_time": round(avg_time, 3),
    })


@app.route("/session/<session_id>")
def session_detail(session_id):
    record = AugmentationSession.query.filter_by(session_id=session_id).first()
    if not record:
        return jsonify({"error": "Session not found"}), 404
    return jsonify({
        "session_id": record.session_id,
        "original_filename": record.original_filename,
        "augmentations_applied": json.loads(record.augmentations_applied),
        "num_copies": record.num_copies,
        "processing_time": record.processing_time,
        "created_at": record.created_at.isoformat(),
        "output_files": json.loads(record.output_files),
        "preset_name": record.preset_name,
    })


# ═══════════════════════════════════════════════════════════════════
# API — Labeling
# ═══════════════════════════════════════════════════════════════════

@app.route("/label/save", methods=["POST"])
def save_label():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    filename = data.get("filename", "")
    label_data = data.get("label_data", {})
    labeled_by = data.get("labeled_by", "Anonymous")

    if not filename:
        return jsonify({"error": "filename is required"}), 400

    # Check if label already exists
    existing = LabeledImage.query.filter_by(filename=filename).first()
    if existing:
        existing.label_data = json.dumps(label_data)
        existing.labeled_by = labeled_by
    else:
        db.session.add(LabeledImage(
            filename=filename,
            label_data=json.dumps(label_data),
            labeled_by=labeled_by,
        ))
    db.session.commit()
    return jsonify({"success": True}), 200


@app.route("/label/<filename>")
def get_label(filename):
    record = LabeledImage.query.filter_by(filename=filename).first()
    if not record:
        return jsonify({"labels": []}), 200
    return jsonify({"labels": json.loads(record.label_data)}), 200


@app.route("/labels/export")
def export_labels():
    records = LabeledImage.query.all()
    data = [{
        "filename": r.filename,
        "labels": json.loads(r.label_data),
        "labeled_by": r.labeled_by,
        "created_at": r.created_at.isoformat(),
    } for r in records]
    buf = io.BytesIO(json.dumps(data, indent=2).encode("utf-8"))
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name="labels_export.json",
        mimetype="application/json",
    )


# ═══════════════════════════════════════════════════════════════════
# API — Get all presets (for UI rendering)
# ═══════════════════════════════════════════════════════════════════

@app.route("/presets")
def get_presets_list():
    """Return a categorized list of all available augmentation presets."""
    from presets import PRESET_CATALOG
    return jsonify(PRESET_CATALOG), 200


# ═══════════════════════════════════════════════════════════════════
# Core Engine — Apply Augmentations
# ═══════════════════════════════════════════════════════════════════

def apply_augmentations(image_path: str, augmentations: dict):
    """Apply the dict of named augmentations to an image. Returns a PIL Image."""
    from PIL import Image as PILImage

    img = PILImage.open(image_path).convert("RGB")
    geo = GeometricAugmentor()
    col = ColorAugmentor()
    noi = NoiseAugmentor()
    adv = AdvancedAugmentor()
    wea = WeatherAugmentor()

    # Geometric
    if "rotation" in augmentations:
        img = geo.rotate(img, float(augmentations["rotation"].get("angle", 15)))
    if "horizontal_flip" in augmentations:
        img = geo.horizontal_flip(img)
    if "vertical_flip" in augmentations:
        img = geo.vertical_flip(img)
    if "random_crop" in augmentations:
        img = geo.random_crop(img, float(augmentations["random_crop"].get("scale", 0.8)))
    if "center_crop" in augmentations:
        img = geo.center_crop(img, float(augmentations["center_crop"].get("scale", 0.9)))
    if "auto_crop" in augmentations:
        img = geo.auto_crop(img, float(augmentations["auto_crop"].get("pad_fraction", 0.1)))
    if "resize" in augmentations:
        p = augmentations["resize"]
        img = geo.resize(img, int(p.get("width", 224)), int(p.get("height", 224)))
    if "translation" in augmentations:
        p = augmentations["translation"]
        img = geo.translate(img, float(p.get("tx", 0.1)), float(p.get("ty", 0.1)))
    if "scaling" in augmentations:
        p = augmentations["scaling"]
        img = geo.scale(img, float(p.get("scale_x", 1.2)), float(p.get("scale_y", 1.2)))
    if "shearing" in augmentations:
        img = geo.shear(img, float(augmentations["shearing"].get("shear", 0.2)))
    if "zoom" in augmentations:
        img = geo.zoom(img, float(augmentations["zoom"].get("factor", 1.2)))

    # Color
    if "brightness" in augmentations:
        img = col.adjust_brightness(img, float(augmentations["brightness"].get("factor", 1.2)))
    if "contrast" in augmentations:
        img = col.adjust_contrast(img, float(augmentations["contrast"].get("factor", 1.2)))
    if "saturation" in augmentations:
        img = col.adjust_saturation(img, float(augmentations["saturation"].get("factor", 1.2)))
    if "hue_shift" in augmentations:
        img = col.hue_shift(img, float(augmentations["hue_shift"].get("shift", 10)))
    if "gamma_correction" in augmentations:
        img = col.gamma_correction(img, float(augmentations["gamma_correction"].get("gamma", 1.2)))
    if "grayscale" in augmentations:
        img = col.to_grayscale(img)

    # Noise / Blur
    if "gaussian_noise" in augmentations:
        img = noi.gaussian_noise(img, float(augmentations["gaussian_noise"].get("std", 25)))
    if "salt_pepper" in augmentations:
        img = noi.salt_and_pepper(img, float(augmentations["salt_pepper"].get("amount", 0.02)))
    if "gaussian_blur" in augmentations:
        img = noi.gaussian_blur(img, int(augmentations["gaussian_blur"].get("kernel", 5)))
    if "motion_blur" in augmentations:
        img = noi.motion_blur(img, int(augmentations["motion_blur"].get("kernel", 15)))
    if "median_blur" in augmentations:
        img = noi.median_blur(img, int(augmentations["median_blur"].get("kernel", 5)))
    if "sharpen" in augmentations:
        img = noi.sharpen(img, float(augmentations["sharpen"].get("strength", 1.5)))

    # Advanced
    if "random_erasing" in augmentations:
        img = adv.random_erasing(img, float(augmentations["random_erasing"].get("probability", 0.5)))
    if "cutout" in augmentations:
        p = augmentations["cutout"]
        img = adv.cutout(img, int(p.get("num_holes", 4)), int(p.get("hole_size", 32)))
    if "perspective" in augmentations:
        img = adv.perspective_transform(img, float(augmentations["perspective"].get("distortion", 0.2)))
    if "elastic" in augmentations:
        p = augmentations["elastic"]
        img = adv.elastic_transform(img, float(p.get("alpha", 50)), float(p.get("sigma", 5)))
    if "clahe" in augmentations:
        img = adv.clahe(img, float(augmentations["clahe"].get("clip_limit", 2.0)))

    # Weather
    if "rain" in augmentations:
        img = wea.add_rain(img, float(augmentations["rain"].get("intensity", 0.3)))
    if "fog" in augmentations:
        img = wea.add_fog(img, float(augmentations["fog"].get("intensity", 0.4)))
    if "snow" in augmentations:
        img = wea.add_snow(img, float(augmentations["snow"].get("intensity", 0.3)))
    if "sun_flare" in augmentations:
        img = wea.add_sun_flare(img, float(augmentations["sun_flare"].get("intensity", 0.5)))
    if "shadow" in augmentations:
        img = wea.add_shadow(img, float(augmentations["shadow"].get("intensity", 0.4)))

    return img


# ═══════════════════════════════════════════════════════════════════
# Preset Engine
# ═══════════════════════════════════════════════════════════════════

def get_preset_augmentations(preset: str) -> dict:
    """Return augmentation dict for a given preset name."""
    from presets import PRESETS
    return PRESETS.get(preset, {})


# ═══════════════════════════════════════════════════════════════════
# Entry Point
# ═══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
