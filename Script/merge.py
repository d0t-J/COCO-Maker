import json


def image_number(image):
    # print(f"called for: {image['file_name']}")
    return int(image["file_name"][:-4])




with open("../40 49.json", "r") as f:
    coco1 = json.load(f)

with open("../50 75.json", "r") as f:
    coco2 = json.load(f)


# print(
#     f"Images\nCOCO1: {len(coco1['images'])}\nCOCO2: {len(coco2['images'])}\n\nAnnotations:\nCOCO1: {len(coco1['annotations'])}\nCOCO2: {len(coco2['annotations'])}"
# )
images = coco1["images"] + coco2["images"]
annotations = coco1["annotations"] + coco2["annotations"]

images1 = coco1["images"]
images2 = coco2["images"]

annotaions1 = coco1["annotations"]
annotaions2 = coco2["annotations"]

# print(
#     len(images),
#     "\t",
#     len(annotations),
#     "\t",
#     type(images),
#     "\n",
#     images[:20],
# )

images = sorted(images, key=image_number)

# print(
#     len(images),
#     "\t",
#     len(annotations),
#     "\t",
#     type(images),
#     "\n",
#     images[:20],
# )

# print(images[::35])

image_id_map = {}

for new_id, image in enumerate(images, start=1):
    image_id_map[new_id] = image

# ! Print Newly Mapped Image IDs
print(len(image_id_map))
# print(image_id_map[36])

for image in image_id_map.items():
    print(image)


# !Before annotations are updated
# for ann in annotations:
#     print(ann)
#     break


for new_id, image in image_id_map.items():
    old_id = image["id"]
    image["id"] = new_id
    # ! Test check
    if old_id == 11:
        print(image)
    for ann in annotations:
        if ann["image_id"] == old_id:
            ann["image_id"] = new_id


# !After annotations are updated
# for ann in annotations:
#     # print(f"{ann['image_id']}\t\t{ann['id']}")
#     print(type(ann))
#     print(ann)
#     break


# ! Annotations check
# count = 0

# for ann in annotations:
#     if count <= 2:
#         if ann["image_id"] == 11:
#             print(ann)
#             print()
#             count += 1
#         # if ann["image_id"] == 35:
#         #     print(ann)
#         #     print()
#         #     count += 1
