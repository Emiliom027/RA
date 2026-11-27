import bpy

scene = bpy.context.scene
scene.use_nodes = True
ng = scene.compositing_node_group
if ng is None:
    ng = bpy.data.node_groups.new("ProbeComp", 'CompositorNodeTree')
    scene.compositing_node_group = ng
ng.nodes.clear()
print("INTERFACE", ng.interface)
rl = ng.nodes.new('CompositorNodeRLayers')
print("RL_OK")
print("NODES_BEFORE_OUT", [n.bl_idname for n in ng.nodes])
for name in ('NodeGroupOutput', 'NodeGroupInput', 'CompositorNodeOutputFile'):
    try:
        n = ng.nodes.new(name)
        print("CREATED", name, "inputs", [(s.name, s.type) for s in n.inputs])
    except Exception as e:
        print("FAIL", name, e)
print("INTERFACE_ITEMS", [(i.name, i.in_out) for i in ng.interface.items_tree])