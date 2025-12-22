# COCO Segmentation Mask Processor

A comprehensive toolkit for merging multiple COCO annotation files and generating segmentation masks from COCO-format datasets. Designed for dental X-ray image segmentation but applicable to any COCO dataset.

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
│   │   └── instances_default.json    # Final merged COCO annotations
│   ├── tasks/                         # Individual task annotation files
│   │   ├── instances_default1.json   # Task 1 annotations
│   │   ├── instances_default2.json   # Task 2 annotations
│   │   ├── instances_default...json
│   │   └── instances_defaultn.json  # Task n annotations
│   └── images/                        # Auto-generated output directory
│       ├── instances/                 # Individual instance masks
│       ├── masks_indexed/             # Category-indexed masks
│       ├── masks_by_class/            # Per-class binary masks
│       ├── visuals/                   # Colored visualizations
│       └── manifest.csv               # Output mapping file
├── Images/                            # Source images directory
├── Script/
│   ├── merge.py                       # Merge multiple COCO JSON files
│   ├── test_merge.py                  # Validation tests for merged data
│   ├── script.ipynb                   # Jupyter notebook for mask generation
│   ├── script.py                      # Python script for mask generation
│   └── requirements.txt               # Python dependencies
├── .gitignore                         # Git ignore rules
└── README.md                          # This file
```

## Usage

### Step 1: Merge Multiple COCO Annotation Files (Optional)

If you have multiple COCO annotation files in the `COCO/tasks/` directory that need to be merged:

1. Place all your task files in `COCO/tasks/` with the naming pattern `instances_default*.json` (e.g., `instances_default1.json`, `instances_default2.json`, etc.)

2. Run the merge script:

    ```bash
    cd Script
    python merge.py
    ```

3. The script will:

    - Automatically discover all matching JSON files in `COCO/tasks/`
    - Sort images by filename number (e.g., 1.png, 2.png, 10.png)
    - Reassign image IDs sequentially starting from 1
    - Reassign annotation IDs sequentially starting from 1
    - Update all annotation references to match new image IDs
    - Output merged file to `COCO/annotations/instances_default.json`

4. Validate the merge (recommended):

    ```bash
    python test_merge.py
    ```

    This will check:

### Merge Script (`merge.py`)

The merge script uses relative paths by default:

```python
tasks_dir = Path("../COCO/tasks")                           # Input directory with task files
output_path = Path("../COCO/annotations/instances_default.json")  # Output merged file
```

Key behaviors:

-   Searches for all files matching `instances_default*.json` pattern
-   Sorts files lexicographically (use natural numbers for proper ordering)
-   Preserves first file's metadata (licenses, info, categories)
-   Sequentially reassigns all IDs starting from 1

### Mask Generation Scripts (`script.py` / `script.ipynb`)

    - Image and annotation counts
    - ID uniqueness (no duplicates)
    - Referential integrity (all annotations point to valid images)
    - Image filename ordering
    - Specific image annotation counts

**Merge Script Features:**

-   Handles any number of input files automatically
-   Preserves categories, licenses, and metadata from the first file
-   Sorts images naturally by filename number
-   Maintains annotation-to-image relationships
-   Provides detailed progress output

### Step 2: Generate Segmentation Masks

#### Option 1: Jupyter Notebook (Recommended for exploration)

1. Open `Script/script.ipynb` in Jupyter Lab or VS Code
2. Configure paths in cell 3:
    ```python
    COCO_JSON = "../COCO/annotations/instances_default.json"
    OUT_DIR = "../COCO/images/"
    ```
3. Run all cells sequentially
4. View results in the `COCO/images/` directory

#### Option 2: Python Script

1. Configure paths in `Script/script.py`:
    ```python
    COCO_JSON = "../COCO/annotations/instances_default.json"
    OUT_DIR = "../COCO/images/"
    ```
2. Run the script:
    ```bash
    cd Script
    python script.py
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

````
COCO/images/
├── instances/
│   ├── 50_ann1.png
│   ├── 50_ann2.png
│   └── 50_ann3.png
├── masks_indexed/
1. **Incisor** - Front teeth used for cutting
2. **Canine** - Pointed teeth for tearing
3. **Premolar** - Teeth with two cusps for crushing
4. **Molar** - Large back teeth for grinding
5. **Lower Teeth** - All teeth in lower jaw
6. **Upper Teeth** - All teeth in upper jaw
7. **Filling** - Dental fillings and restorations

## Technical Details

### Merge Algorithm

The `merge.py` script implements an ID reassignment algorithm:

1. **File Discovery**: Uses `pathlib.glob()` to find all matching JSON files
2. **Image Processing**:
   - Sorts images by numeric filename (e.g., "45.png" → 45)
   - Creates an old_id → new_id mapping
   - Reassigns sequential IDs starting from provided counter
3. **Annotation Processing**:
   - Updates annotation IDs sequentially
   - Remaps `image_id` references using the image ID mapping
   - Preserves all other annotation properties
4. **Metadata Handling**:
   - Uses first file's licenses, info, and categories
   - Assumes all files have compatible category definitions

### Test Suite

The `test_merge.py` script validates:

- **ID Uniqueness**: Ensures no duplicate image or annotation IDs
- **Referential Integrity**: Verifies all annotations reference valid images
- **Sequential Ordering**: Confirms images are sorted by filename number
- **Counts**: Displays total images and annotations
- **Spot Checks**: Tests specific images and their annotation countscat3.png
├── visuals/
│   └── 50_visual.png
└── manifest.csv
```Workflow Example

For a complete workflow with multiple annotation files:

```bash
cd Script

# Step 1: Merge all task files
python merge.py
# Output:
# Found 4 files:
#   - instances_default1.json
#   - instances_default2.json
#   - instances_default49.json
#   - instances_default50.json
# Processing: instances_default1.json
# Processing: instances_default2.json
# ...

# Step 2: Validate the merge
python test_merge.py
# Output:
# Images: 75
# Annotations: 450
# 1 75 75
# 1 450 450
# Broken annotations: 0
# 45.png image id: 45
# Annotations for 45.png: 6

# Step 3: Generate masks
python script.py
# Generates all masks in COCO/images/
````

## Troubleshooting

### Merge Script Issues

**"Error: No files found in ../COCO/tasks"**

-   Ensure your annotation files are in the `COCO/tasks/` directory
-   Check that files match the pattern `instances_default*.json`
-   Verify you're running the script from the `Script/` directory

**Broken annotations after merge**

-   Run `test_merge.py` to identify issues
-   Check that all image IDs in annotations exist in the images list
-   Verify source files have valid COCO format

**Images out of order**

-   The merge script sorts images by filename number (extracts integer from filename)
-   Ensure filenames follow a numeric pattern (e.g., `1.png`, `2.png`, `10.png`)
-   Files like `image_1.png` may not sort correctly with current implementation

### Mask Generation Issues

**"Image has no annotations"**

-   Some images in your dataset have no annotations. This is normal; the script skips them.

**"pycocotools is not installed"**

-   If you encounter RLE-format annotations, install:

```bash
pip install pycocotools
```

**Overlapping annotations**

-   When multiple annotations overlap, later annotations (by COCO order) overwrite earlier ones in indexed and class masks.

**File paths not found**

-   Ensure you're running scripts from the `Script/` directory
-   Check that relative paths in configuration point to correct locations
-   Use absolute paths if needed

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
