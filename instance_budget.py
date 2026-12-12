"""Measure triangles in a Blender dependency graph without realizing instances."""
from collections import Counter
import json
import sys


def measure(graph, top=10, include_names=False):
    """Call once per evaluation. No RNA wrappers survive the iteration."""
    counts = Counter()
    sizes = {}
    labels = {}
    generated = 0
    for item in graph.object_instances:
        obj = item.object
        if obj.type != 'MESH':
            continue
        generated += int(item.is_instance)
        mesh = obj.data
        key = mesh.as_pointer()
        counts[key] += 1
        if key not in sizes:
            if include_names:
                labels[key] = obj.original.name_full
            sizes[key] = sum(len(p.vertices) - 2 for p in mesh.polygons)

    rows = [
        {
            **({'example_object': labels[key]} if include_names else {}),
            'copies': n,
            'triangles_each': sizes[key],
            'triangles_total': sizes[key] * n,
        }
        for key, n in counts.items()
    ]
    rows.sort(key=lambda r: (r['triangles_total'], r['copies']), reverse=True)
    return {
        'mesh_occurrences': sum(counts.values()),
        'generated_occurrences': generated,
        'distinct_evaluated_meshes': len(sizes),
        'triangles_once_per_mesh': sum(sizes.values()),
        'triangles_across_occurrences': sum(r['triangles_total'] for r in rows),
        'largest_contributors': rows[:max(0, top)],
    }


if __name__ == '__main__':
    import bpy

    graph = bpy.context.evaluated_depsgraph_get()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    result = measure(graph, include_names="--names" in args)
    result.update(blender=bpy.app.version_string, mode=graph.mode)
    print('INSTANCE_BUDGET ' + json.dumps(result, sort_keys=True), flush=True)
