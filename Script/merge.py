import json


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
    with open("../40 49.json", "r") as f:
        coco1 = json.load(f)

    with open("../50 75.json", "r") as f:
        coco2 = json.load(f)

    # ! These lists will serve as universal storages for images and annotations. Avvoids duplication and overlapping ids
    global_images = []
    global_annoations = []

    img_id = 1
    ann_id = 1

    for coco in [coco1, coco2]:
        imgs, anns, img_id, ann_id = process_coco(coco, img_id, ann_id)
        global_images.extend(imgs)
        global_annoations.extend(anns)

    merged_data = {
        "licenses": coco1.get("licenses", []),
        "info": coco1.get("info", {}),
        "categories": coco1["categories"],
        "images": global_images,
        "annotations": global_annoations,
    }
    with open("../COCO/annotations/instances_default.json", "w") as f:
        json.dump(merged_data, f, indent=2)


if __name__ == "__main__":
    main()
