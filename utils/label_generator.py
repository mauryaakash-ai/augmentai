"""
Label generator utility for exporting annotations in various formats.
Supports YOLO, COCO, Pascal VOC, etc.
"""
import os
import json
import xml.etree.ElementTree as ET


class LabelGenerator:
    """Generate annotation files in multiple formats."""

    def __init__(self, config: dict):
        self.labeled_folder = config.get("LABELED_FOLDER", "static/uploads/labeled")
        os.makedirs(self.labeled_folder, exist_ok=True)

    def export_yolo(self, filename: str, labels: list, img_width: int, img_height: int) -> str:
        """
        Export labels in YOLO format (class_id x_center y_center width height).
        Returns the path to the saved .txt file.
        """
        base_name = os.path.splitext(filename)[0]
        txt_path = os.path.join(self.labeled_folder, f"{base_name}.txt")

        with open(txt_path, "w") as f:
            for label in labels:
                class_id = label.get("class_id", 0)
                bbox = label.get("bbox", {})
                x1, y1 = bbox.get("x1", 0), bbox.get("y1", 0)
                x2, y2 = bbox.get("x2", img_width), bbox.get("y2", img_height)

                # Convert to YOLO format (normalized centre + dims)
                x_center = ((x1 + x2) / 2) / img_width
                y_center = ((y1 + y2) / 2) / img_height
                w = (x2 - x1) / img_width
                h = (y2 - y1) / img_height

                f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {w:.6f} {h:.6f}\n")

        return txt_path

    def export_coco(self, annotations: list) -> str:
        """
        Export labels in COCO JSON format.
        annotations: list of dicts with filename, labels, width, height.
        """
        coco_data = {
            "images": [],
            "annotations": [],
            "categories": [],
        }

        annotation_id = 1
        for idx, ann in enumerate(annotations):
            image_id = idx + 1
            coco_data["images"].append({
                "id": image_id,
                "file_name": ann["filename"],
                "width": ann["width"],
                "height": ann["height"],
            })

            for label in ann["labels"]:
                bbox = label.get("bbox", {})
                x1 = bbox.get("x1", 0)
                y1 = bbox.get("y1", 0)
                x2 = bbox.get("x2", ann["width"])
                y2 = bbox.get("y2", ann["height"])
                w = x2 - x1
                h = y2 - y1

                coco_data["annotations"].append({
                    "id": annotation_id,
                    "image_id": image_id,
                    "category_id": label.get("class_id", 0),
                    "bbox": [x1, y1, w, h],
                    "area": w * h,
                    "iscrowd": 0,
                })
                annotation_id += 1

        json_path = os.path.join(self.labeled_folder, "coco_annotations.json")
        with open(json_path, "w") as f:
            json.dump(coco_data, f, indent=2)

        return json_path

    def export_pascal_voc(self, filename: str, labels: list, img_width: int, img_height: int) -> str:
        """
        Export labels in Pascal VOC XML format.
        """
        base_name = os.path.splitext(filename)[0]
        xml_path = os.path.join(self.labeled_folder, f"{base_name}.xml")

        root = ET.Element("annotation")
        ET.SubElement(root, "filename").text = filename
        size_elem = ET.SubElement(root, "size")
        ET.SubElement(size_elem, "width").text = str(img_width)
        ET.SubElement(size_elem, "height").text = str(img_height)
        ET.SubElement(size_elem, "depth").text = "3"

        for label in labels:
            obj = ET.SubElement(root, "object")
            ET.SubElement(obj, "name").text = label.get("class_name", "object")
            bbox = label.get("bbox", {})
            bndbox = ET.SubElement(obj, "bndbox")
            ET.SubElement(bndbox, "xmin").text = str(int(bbox.get("x1", 0)))
            ET.SubElement(bndbox, "ymin").text = str(int(bbox.get("y1", 0)))
            ET.SubElement(bndbox, "xmax").text = str(int(bbox.get("x2", img_width)))
            ET.SubElement(bndbox, "ymax").text = str(int(bbox.get("y2", img_height)))

        tree = ET.ElementTree(root)
        tree.write(xml_path, encoding="utf-8", xml_declaration=True)
        return xml_path
