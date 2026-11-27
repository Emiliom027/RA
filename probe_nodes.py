import bpy

print([n for n in dir(bpy.types) if n.startswith("CompositorNode")])
