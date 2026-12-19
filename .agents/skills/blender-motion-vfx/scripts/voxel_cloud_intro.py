"""
Standalone Blender 5.2+ bpy script:
Builds a 15-second (900 frames @ 60fps, 1920x1080) floating voxel-island + cloud-parting
reveal with EEVEE motion blur, Compositor FOG_GLOW glare, and RGBA transparent PNG export.

Usage:
  blender -b --python voxel_cloud_intro.py
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_render(scene: bpy.types.Scene, output_dir: Path) -> None:
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.frame_start = 1
    scene.frame_end = 900  # 15 seconds @ 60fps
    scene.render.film_transparent = True
    scene.render.use_motion_blur = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    output_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(output_dir / "frame_")


def setup_compositor(scene: bpy.types.Scene) -> None:
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new(type="CompositorNodeRLayers")
    glare = tree.nodes.new(type="CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 0.85
    glare.mix = 0.15
    comp = tree.nodes.new(type="CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], comp.inputs["Image"])


def create_material(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.45) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def build_voxel_island() -> bpy.types.Object:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=2.6, location=(0, 0, 0))
    island = bpy.context.active_object
    island.name = "FloatingVoxelIsland"
    island.scale = (1.4, 1.4, 0.55)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    remesh = island.modifiers.new(name="VoxelBlocks", type="REMESH")
    remesh.mode = "BLOCKS"
    remesh.octree_depth = 6
    remesh.use_remove_disconnected = True

    island.data.materials.append(create_material("IslandMat", (0.14, 0.52, 0.44, 1.0), roughness=0.55))

    # Gentle floating bobbing + slow turntable rotation
    island.location = (0.0, 0.0, 0.0)
    island.keyframe_insert(data_path="location", frame=1)
    island.keyframe_insert(data_path="rotation_euler", frame=1)
    island.location = (0.0, 0.0, 0.35)
    island.keyframe_insert(data_path="location", frame=450)
    island.location = (0.0, 0.0, 0.0)
    island.rotation_euler = (0.0, 0.0, math.radians(120))
    island.keyframe_insert(data_path="location", frame=900)
    island.keyframe_insert(data_path="rotation_euler", frame=900)
    return island


def build_cloud_cards() -> None:
    cloud_mat = create_material("CloudMat", (0.94, 0.96, 1.0, 0.85), roughness=0.95)
    positions = [
        (-2.2, -7.5, 0.4, -1.0),
        (2.4, -7.0, 0.2, 1.0),
        (-1.8, -5.2, -0.5, -1.0),
        (2.0, -4.8, 0.6, 1.0),
    ]
    for idx, (x, y, z, side) in enumerate(positions):
        bpy.ops.mesh.primitive_plane_add(size=4.5, location=(x, y, z), rotation=(math.radians(90), 0.0, 0.0))
        card = bpy.context.active_object
        card.name = f"CloudPart_{idx}"
        card.scale = (1.3, 0.7, 1.0)
        card.data.materials.append(cloud_mat)
        card.keyframe_insert(data_path="location", frame=1)
        card.location = (x + side * 4.8, y, z)
        card.keyframe_insert(data_path="location", frame=240)


def build_lighting_and_camera(scene: bpy.types.Scene) -> None:
    bpy.ops.object.light_add(type="AREA", location=(5.0, -5.0, 7.0))
    key = bpy.context.active_object
    key.data.energy = 600.0
    key.data.size = 4.0

    bpy.ops.object.light_add(type="SUN", location=(-4.0, 3.0, 8.0))
    sun = bpy.context.active_object
    sun.data.energy = 2.5

    bpy.ops.object.camera_add(location=(0.0, -12.5, 1.6), rotation=(math.radians(82), 0.0, 0.0))
    cam = bpy.context.active_object
    cam.name = "IntroCamera"
    cam.data.lens = 35.0
    scene.camera = cam

    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.0, -7.6, 1.2)
    cam.keyframe_insert(data_path="location", frame=900)


def main() -> None:
    clear_scene()
    scene = bpy.context.scene
    out_dir = Path(__file__).resolve().parent / "render_voxel_intro"
    configure_render(scene, out_dir)
    setup_compositor(scene)
    build_voxel_island()
    build_cloud_cards()
    build_lighting_and_camera(scene)

    blend_path = Path(__file__).resolve().parent / "intro_scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[OK] Saved Blender scene to {blend_path}")
    print(f"[OK] Ready for headless render to {out_dir}")


if __name__ == "__main__":
    main()
