"""Run from the project root with Blender in background mode, without saving scenes."""
from pathlib import Path
import bpy

for name in ("liu-bei", "guan-yu", "zhang-fei"):
    path = Path("Saved/Preview", f"char-{name}.glb").resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = bpy.ops.import_scene.gltf(filepath=str(path))
    assert result == {"FINISHED"}
    body = bpy.data.objects["char-" + name]
    armature = body.find_armature()
    assert armature is not None and len(body.material_slots) == 2
    actions = {action.name for action in bpy.data.actions}
    assert {"Idle", "Attack", "Run"} <= actions
    bones = armature.data.bones
    for side in ("L", "R"):
        if name == "liu-bei":
            assert bones["sword_" + side].parent.name == "wrist_" + side
        else:
            assert bones["wrist_" + side].parent.name == "pole"
    bpy.context.view_layer.update()
    height = body.dimensions.z
    assert 1.1 < height < 1.7
    print(f"PASS {name} {height:.3f}m, {len(bones)} joints, 2 materials, Idle Run Attack, grips")

for suffix in ("", "-gold"):
    name = "boss-zhang-jiao" + suffix
    path = Path("Saved/Preview", name + ".glb").resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(path)) == {"FINISHED"}
    armature = bpy.data.objects[name].find_armature()
    assert {"charm_L", "charm_R"} <= set(armature.data.bones.keys())
    assert {"Idle", "Run", "ThrowLeft", "ThrowRight"} <= {a.name for a in bpy.data.actions}
    print(f"PASS {name} both talismans, Idle Run ThrowLeft ThrowRight")
