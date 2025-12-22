import json
from pathlib import Path


def image_number(image):
    # print(f"called for: {image['file_name']}")
    return int(image["file_name"][:-4])


def process_coco(coco, start_image_id, start_ann_id):
    image_id_map = {}
    new_images = []
    new_annotations = []

    images = sorted(coco["images"], key=image_number)
    annotations = coco["annotations"]

    for image in images:
        old_id = image["id"]
        image["id"] = start_image_id
        image_id_map[old_id] = start_image_id
        new_images.append(image)
        start_image_id += 1

    for ann in annotations:
        ann["id"] = start_ann_id
        old_ann_img_id = ann["image_id"]
        ann["image_id"] = image_id_map[old_ann_img_id]
        new_annotations.append(ann)
        start_ann_id += 1

    return new_images, new_annotations, start_image_id, start_ann_id


def main():
 
    # Get all matching JSON files
    tasks_dir = Path("../COCO/tasks")
    json_files = sorted(tasks_dir.glob("instances_default*.json"))

    if not json_files:
        print(f"Error: No files found in {tasks_dir}")
        return

    print(f"Found {len(json_files)} files:")
    for f in json_files:
        print(f"  - {f.name}")

    global_images = []
    global_annotations = []

    img_id = 1
    ann_id = 1

    for json_file in json_files:
        print(f"Processing: {json_file.name}")
        with json_file.open("r") as f:
            coco = json.load(f)

        imgs, anns, img_id, ann_id = process_coco(coco, img_id, ann_id)
        global_images.extend(imgs)
        global_annotations.extend(anns)

    # Use first file's metadata
    with json_files[0].open("r") as f:
        first_coco = json.load(f)

    merged_data = {
        "licenses": first_coco.get("licenses", []),
        "info": first_coco.get("info", {}),
        "categories": first_coco["categories"],
        "images": global_images,
        "annotations": global_annotations,
    }

    output_path = Path("../COCO/annotations/instances_default.json")
    with output_path.open("w") as f:
        json.dump(merged_data, f, indent=2)
    


if __name__ == "__main__":
    main()
