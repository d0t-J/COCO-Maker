# COCO Segmentation Mask Processor

## Requirements

### Using pip

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install opencv-python numpy pycocotools
```

### Using conda

```bash
conda install -c conda-forge opencv numpy
conda install -c conda-forge pycocotools
```

Or create a new environment:

```bash
conda create -n segimg python=3.11
conda activate segimg
conda install -c conda-forge opencv numpy pycocotools
```

### Dependencies

-   `numpy` - Array operations
-   `opencv-python` (cv2) - Image processing and mask generation
-   `pycocotools` - COCO format utilities (optional, for RLE format support)

## Project Structure

```
./
├── COCO/
│   ├── annotations/
│   │   └── instances_default.json    # Input COCO annotations
│   └── images/                        # Auto-generated output directory
│       ├── instances/                 # Individual instance masks
│       ├── masks_indexed/             # Category-indexed masks
│       ├── masks_by_class/            # Per-class binary masks
│       ├── visuals/                   # Colored visualizations
│       └── manifest.csv               # Output mapping file
├── Script/
│   ├── coco.ipynb                     # Jupyter notebook version
│   └── coco.py                        # Python script version
├── .gitignore                         # Git ignore rules
├── requirements.txt                   # Python dependencies
└── README.md
```

## Usage

### Option 1: Jupyter Notebook (Recommended for exploration)

1. Open `Script/coco.ipynb` in Jupyter Lab or VS Code
2. Configure paths in cell 3:
    ```python
    COCO_JSON = "../COCO/annotations/instances_default.json"
    OUT_DIR = "../COCO/images/"
    ```
3. Run all cells sequentially
4. View results in the `COCO/images/` directory

### Option 2: Python Script

1. Configure paths in `Script/coco.py`:
    ```python
    COCO_JSON = "../COCO/annotations/instances_default.json"
    OUT_DIR = "../COCO/images/"
    ```
2. Run the script:
    ```bash
    cd Script
    python coco.py
    ```

## Configuration

Edit the following variables to customize paths:

```python
COCO_JSON = "../COCO/annotations/instances_default.json"  # Input COCO JSON
OUT_DIR = "../COCO/images/"                               # Output directory
```

The tool automatically creates these subdirectories:

-   `instances/` - Individual annotation masks
-   `masks_indexed/` - Category-indexed masks (8-bit or 16-bit PNG)
-   `masks_by_class/` - Per-category masks
-   `visuals/` - Color-coded visualizations

## Input Format

The tool expects a COCO JSON file with the following structure:

```json
{
  "images": [
    {
      "id": 1,
      "width": 1024,
      "height": 1024,
      "file_name": "image.png"
    }
  ],
  "annotations": [
    {
      "id": 1,
      "image_id": 1,
      "category_id": 1,
      "segmentation": [[x1, y1, x2, y2, ...]],  // Polygon format
      "bbox": [x, y, width, height]
    }
  ],
  "categories": [
    {
      "id": 1,
      "name": "Incisor",
      "supercategory": ""
    }
  ]
}
```

## Output

### Generated Files

1. **Instance Masks** (`instances/`)

    - Format: `{basename}_ann{annotation_id}.png`
    - Binary masks (0/255) for each annotation
    - Example: `50_ann1.png`, `50_ann2.png`

2. **Indexed Masks** (`masks_indexed/`)

    - Format: `{basename}.png`
    - Pixel values represent category IDs
    - 8-bit for ≤255 categories, 16-bit for more
    - Example: `50.png` (pixels = category IDs)

3. **Class Masks** (`masks_by_class/`)

    - Format: `{basename}_cat{category_id}.png`
    - Binary masks for each category
    - Example: `50_cat1.png`, `50_cat2.png`

4. **Visualizations** (`visuals/`)

    - Format: `{basename}_visual.png`
    - Color-coded overlay of all annotations
    - Example: `50_visual.png`

5. **Manifest CSV** (`manifest.csv`)
    - Columns: `image_id`, `file_name`, `ann_id`, `category_id`, `instance_mask`, `class_mask`, `bbox`
    - Maps all relationships between images, annotations, and generated masks

### Example Output

For an image `50.png` with 3 annotations (categories 1, 2, 3):

```
COCO/images/
├── instances/
│   ├── 50_ann1.png
│   ├── 50_ann2.png
│   └── 50_ann3.png
├── masks_indexed/
│   └── 50.png
├── masks_by_class/
│   ├── 50_cat1.png
│   ├── 50_cat2.png
│   └── 50_cat3.png
├── visuals/
│   └── 50_visual.png
└── manifest.csv
```

## Supported Segmentation Formats

-   ✅ **Polygon**: List of `[x1, y1, x2, y2, ...]` coordinates
-   ✅ **RLE** (Run-Length Encoding): Requires `pycocotools`

## Example Categories (Dental X-Ray)

The example dataset includes:

-   Incisor
-   Canine
-   Premolar
-   Molar
-   Filling

## Troubleshooting

### "Image has no annotations"

Some images in your dataset have no annotations. This is normal; the script skips them.

### "pycocotools is not installed"

If you encounter RLE-format annotations, install:

```bash
pip install pycocotools
```

### Overlapping annotations

When multiple annotations overlap, later annotations (by COCO order) overwrite earlier ones in indexed and class masks.
