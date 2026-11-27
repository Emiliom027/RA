import bpy

print([n for n in dir(bpy.types) if n.startswith("NodeGroup")])
print([n for n in dir(bpy.types) if "Composite" in n])