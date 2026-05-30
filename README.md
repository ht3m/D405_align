# D405 Camera Capture

This project captures color images and depth images from an Intel RealSense D405 camera.

## Requirements

Install Python 3.8 or newer, then install these Python packages:

```bash
pip install pyrealsense2 numpy opencv-python
```

Required libraries:

- `pyrealsense2`: Intel RealSense SDK Python wrapper, used to access the D405 camera, depth stream, color stream, temporal filter, and depth-to-color alignment.
- `numpy`: used for image array conversion and median filtering.
- `opencv-python`: used for image display, keyboard input, color mapping, and image saving.

## Usage

Run:

```bash
python camera_d405.py
```

Controls:

- Press `s` to capture one group of images.
- Press `q` to quit.

The program saves captured images into the `photos/` folder. It also saves aligned camera intrinsics to:

```text
photos/d405_aligned_intrinsics.json
```

## Git Ignore

The repository ignores generated image folders and Python cache files:

- `photos/`
- `re_pic/`
- `__pycache__/`
