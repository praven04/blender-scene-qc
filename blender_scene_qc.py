#!/usr/bin/env python3
"""Blender automation: build a scene from code, render it, and verify the render.

Two ways to run:
  python blender_scene_qc.py [--width 640 --height 360 --out render.png]      (pip install bpy numpy)
  blender -b -P blender_scene_qc.py -- --width 640 --height 360 --out render.png   (installed Blender)
Exit code 0 = all checks pass, 1 = a check failed.
"""
import argparse, math, os, sys
import bpy
import numpy as np

def build_scene(width, height):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"          # fast, CPU only, no GPU needed
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "OBJECT"

    # three coloured objects
    spec = [("cube", (-2.5, 0, 0), (0.9, 0.2, 0.2, 1)),
            ("sphere", (0, 0, 0), (0.2, 0.7, 0.3, 1)),
            ("cone", (2.5, 0, 0), (0.2, 0.4, 0.9, 1))]
    for kind, loc, col in spec:
        if kind == "cube":   bpy.ops.mesh.primitive_cube_add(location=loc)
        if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(location=loc)
        if kind == "cone":   bpy.ops.mesh.primitive_cone_add(location=loc)
        bpy.context.object.color = col

    bpy.ops.object.camera_add(location=(0, -13, 2.0), rotation=(math.radians(82), 0, 0))
    sc.camera = bpy.context.object
    return sc

def render(sc, out):
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)

def check(sc, out, width, height):
    fails = []
    meshes = [o for o in sc.objects if o.type == "MESH"]
    if len(meshes) != 3: fails.append(f"expected 3 meshes, found {len(meshes)}")
    img = bpy.data.images.load(out)
    if tuple(img.size) != (width, height): fails.append(f"size {tuple(img.size)} != {(width, height)}")
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    if px.mean() < 0.05: fails.append("image is almost black")
    if px.std() < 0.02: fails.append("image has no detail (flat)")
    print(f"meshes={len(meshes)} size={tuple(img.size)} mean={px.mean():.3f} std={px.std():.3f}")
    return fails

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--out", default="render.png")
    # inside Blender, our args come after '--'
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = ap.parse_args(argv)
    a.out = os.path.abspath(a.out)   # Blender would otherwise resolve a bare name against C:\
    sc = build_scene(a.width, a.height)
    render(sc, a.out)
    fails = check(sc, a.out, a.width, a.height)
    print("FAIL: " + "; ".join(fails) if fails else "PASS")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
