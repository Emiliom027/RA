import bpy
import os

PROY = r"C:\Users\josee\Nextcloud\Documents\O&M\INTERACCION HUMANO COMPUTADOR\PRACTICA FINAL"
PNG_OUT = os.path.join(PROY, "proyecto-ihc-ra", "preview_render.png")

scene = bpy.context.scene
scene.use_nodes = True
ng = scene.compositing_node_group
ng.nodes.clear()

rl = ng.nodes.new('CompositorNodeRLayers')
glare = ng.nodes.new('CompositorNodeGlare')
out = ng.nodes.new('NodeGroupOutput')

ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')

rl.location = (-400, 0)
glare.location = (-150, 0)
out.location = (150, 0)

ng.links.new(rl.outputs['Image'], glare.inputs['Image'])
ng.links.new(glare.outputs['Image'], out.inputs[0])

scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.filepath = PNG_OUT
bpy.ops.render.render(write_still=True)
print("RENDER_OK", PNG_OUT)