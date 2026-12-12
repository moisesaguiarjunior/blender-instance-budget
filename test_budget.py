"""Run with Blender in background on factory settings. No files are saved."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instance_budget import measure


def sample():
    return measure(bpy.context.evaluated_depsgraph_get())


# Never touch a user's open scene, even when called from the Text Editor.
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Use blender -b --factory-startup --python-exit-code 1 -P test_budget.py")
scene = bpy.data.scenes.new("Budget test")
bpy.context.window.scene = scene
assert sample()['mesh_occurrences'] == 0
source = bpy.data.collections.new("One quad")
mesh = bpy.data.meshes.new("Quad")
mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
mesh.update()
obj = bpy.data.objects.new('Tile', mesh)
source.objects.link(obj)
for i in range(12):
    instancer = bpy.data.objects.new('Copy', None)
    instancer.instance_type = 'COLLECTION'
    instancer.instance_collection = source
    instancer.location.x = i
    scene.collection.objects.link(instancer)
first = sample()
assert first == {
    'mesh_occurrences': 12, 'generated_occurrences': 12,
    'distinct_evaluated_meshes': 1, 'triangles_once_per_mesh': 2,
    'triangles_across_occurrences': 24,
    'largest_contributors': [{'copies': 12, 'triangles_each': 2, 'triangles_total': 24}],
}, first
sub = obj.modifiers.new('Subdivide', 'SUBSURF')
sub.levels = 1
second = sample()
assert second['triangles_once_per_mesh'] == 8, second
assert second['triangles_across_occurrences'] == 96, second
assert len(mesh.polygons) == 1
print('PASS empty scene, collection instances, evaluated subdivision, original unchanged')
graph = bpy.context.evaluated_depsgraph_get()
assert measure(graph, top=0)['largest_contributors'] == []
named = measure(graph, include_names=True)
assert named['largest_contributors'][0]['example_object'] == obj.name_full
print('PASS optional names and empty ranking')
