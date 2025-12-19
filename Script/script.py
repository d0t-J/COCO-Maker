import os
import json
import csv
import numpy as np
import cv2

from collections import defaultdict

try:
    from pycocotools import mask as maskutils

    HAS_PYCOCO = True
except Exception as e:
    print(e)
    HAS_PYCOCO = False
COCO_JSON = "../COCO/annotations/instances_default.json"
OUT_DIR = "../COCO/images/"


os.makedirs(OUT_DIR, exist_ok=True)

INST_DIR = os.path.join(OUT_DIR, "instances")
IDX_DIR = os.path.join(OUT_DIR, "masks_indexed")
CLASSES_DIR = os.path.join(OUT_DIR, "masks_by_class")
VIS_DIR = os.path.join(OUT_DIR, "visuals")

# print(f"{INST_DIR}\n{IDX_DIR}\n{CLASSES_DIR}\n{VIS_DIR}")


def draw_polygon(mask, segmentation, value=1):
    """
    segmentation: list of polygons; each polygon is [x1,y1,x2,y2,...]
    mask: numpy array (H,W) dtype=uint8 or similar
    value: value to fill
    """

    for poly in segmentation:
        if len(poly) < 6:
            continue

    pts = np.array(poly, dtype=np.float32).reshape(-1, 2)
    pts = np.round(pts).astype(np.int32)

    pts[:, 0] = np.clip(pts[:, 0], 0, mask.shape[1] - 1)
    pts[:, 1] = np.clip(pts[:, 1], 0, mask.shape[0] - 1)
    cv2.fillPoly(mask, [pts], color=int(value))


def id2color(cid):
    np.random.seed(int(cid))
    col = tuple((np.random.randint(50, 225, size=3)).tolist())
    return col


for d in (INST_DIR, IDX_DIR, CLASSES_DIR, VIS_DIR):
    os.makedirs(d, exist_ok=True)

with open(COCO_JSON, "r") as f:
    coco = json.load(f)

images = {img["id"]: img for img in coco.get("images", {})}

# images
file_names = [d["file_name"] for d in images.values()]

# print(file_names)

anns_by_image = defaultdict(list)

for ann in coco.get("annotations", []):
    anns_by_image[ann["image_id"]].append(ann)

# anns_by_image

categories = {c["id"]: c for c in coco.get("categories", [])}
# print(categories)

manifest_path = os.path.join(OUT_DIR, "manifest.csv")
csv_fields = [
    "image_id",
    "file_name",
    "ann_id",
    "category_id",
    "instance_mask",
    "class_mask",
    "bbox",
]
csv_rows = []
for img_id, img_info in images.items():
    H = img_info.get("height")
    W = img_info.get("width")
    file_name = img_info.get("file_name")
    base = os.path.splitext(file_name)[0]

    indexed_mask = np.zeros((H, W), dtype=np.uint16)
    class_masks = defaultdict(lambda: np.zeros((H, W), dtype=np.uint8))

    anns = anns_by_image.get(img_id, [])
    if len(anns) == 0:
        print(f"Image {file_name} has no annotations.")
        continue

    visual = np.zeros((H, W, 3), dtype=np.uint8)

    for ann in anns:
        ann_id = ann["id"]
        category_id = ann["category_id"]
        seg = ann.get("segmentation", None)
        bbox = ann.get("bbox", None)
        iscrowd = ann.get("iscrowd", 0)

        inst_mask = np.zeros((H, W), dtype=np.uint8)

        if seg is None:
            print(f"Annotation {ann_id} has no segmentation")
            continue
        if isinstance(seg, list):
            draw_polygon(inst_mask, seg, value=255)
        elif isinstance(seg.dict):
            if HAS_PYCOCO:
                rle = seg
                decoded = maskutils.decode(rle)

                if decoded.ndim == 3:
                    decoded = np.any(decoded, axis=2).astype(np.uint8)
                inst_mask[decoded == 1] = 255
            else:
                raise RuntimeError(
                    "Ecnountered RLE segmentation but pycocotools is not installed"
                )
        else:
            print(f"Unknown segmentation type for ann {ann_id}")
            continue

        inst_file_name = f"{base}_ann{ann_id}.png"
        inst_path = os.path.join(INST_DIR, inst_file_name)
        cv2.imwrite(inst_path, inst_mask)  # binary mask

        # Update class masks + indexed mask
        # If multiple instances overlap, later annotations overwrite earlier ones (COCO order).
        indexed_mask[inst_mask == 255] = int(category_id)
        class_masks[category_id][inst_mask == 255] = 255

        # For visualization, paint the instance area with the category color
        color = id2color(category_id)
        visual[inst_mask == 255] = color

        # append to manifest
        csv_rows.append(
            {
                "image_id": img_id,
                "file_name": file_name,
                "ann_id": ann_id,
                "category_id": category_id,
                "instance_mask": inst_path,
                "class_mask": None,
                "bbox": bbox,
            }
        )

    # Save indexed mask (cast to uint16 or uint8 as needed)
    # if your categories <=255 you can cast to uint8 otherwise leave as uint16
    max_cat = int(indexed_mask.max())
    if max_cat <= 255:
        indexed_to_save = indexed_mask.astype(np.uint8)
    else:
        indexed_to_save = indexed_mask.astype(np.uint16)

    idx_path = os.path.join(IDX_DIR, f"{base}.png")
    # cv2.imwrite will write 16-bit PNG for uint16 arrays, and 8-bit for uint8
    cv2.imwrite(idx_path, indexed_to_save)

    # Save per-class binary masks and update manifest rows with class mask path
    for cid, mask in class_masks.items():
        cls_fname = f"{base}_cat{cid}.png"
        cls_path = os.path.join(CLASSES_DIR, cls_fname)
        cv2.imwrite(cls_path, mask)
        # update manifest csv rows for this image and this category
        # find rows with this image and category and set class_mask field
        for r in csv_rows:
            if r["image_id"] == img_id and r["category_id"] == cid:
                r["class_mask"] = cls_path

    # Save visual
    vis_path = os.path.join(VIS_DIR, f"{base}_visual.png")
    cv2.imwrite(vis_path, visual)

    print(f"[OK] Processed {file_name} -> instances:{len(anns)}  indexed:{idx_path}")

with open(manifest_path, "w", newline="") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=csv_fields)
    writer.writeheader()
    for r in csv_rows:
        writer.writerow(r)
