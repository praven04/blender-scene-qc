# blender-scene-qc

Builds a Blender scene from Python code, renders it headless, and verifies the render.

## Run
```
pip install bpy numpy
python blender_scene_qc.py --width 640 --height 360 --out render.png
```
Exit code 0 = pass, 1 = fail.

## What it checks
- the scene has exactly 3 mesh objects
- the render has the requested resolution
- the image is not black and not flat (it has real detail)

It uses the fast Workbench engine, so it runs on CPU in a few seconds with no GPU.
