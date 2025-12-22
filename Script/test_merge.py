import json

with open("../COCO/annotations/merged.json", "r") as f:
    coco = json.load(f)


global_images = coco["images"]
global_annotations = coco["annotations"]
print("Images:", len(global_images))
print("Annotations:", len(global_annotations))

image_ids = [img["id"] for img in global_images]
ann_ids = [ann["id"] for ann in global_annotations]

print(min(image_ids), max(image_ids), len(image_ids))
print(min(ann_ids), max(ann_ids), len(ann_ids))

assert len(image_ids) == len(set(image_ids))
assert len(ann_ids) == len(set(ann_ids))

# ! Referential Integrity Test. used to check if annotations point to the valid images or not
image_id_set = set(image_ids)

broken = []
for ann in global_annotations:
    if ann["image_id"] not in image_id_set:
        broken.append(ann)

print("Broken annotations:", len(broken))
# ! End


img_45 = [img for img in global_images if img["file_name"] == "45.png"][0]
print("45.png image id:", img_45["id"])

anns_45 = [ann for ann in global_annotations if ann["image_id"] == img_45["id"]]
print("Annotations for 45.png:", len(anns_45))

for i in range(len(global_images) - 1):
    a = int(global_images[i]["file_name"][:-4])
    b = int(global_images[i + 1]["file_name"][:-4])
    assert a < b
