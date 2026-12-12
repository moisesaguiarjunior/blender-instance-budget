# Blender Instance Budget

Which would you simplify first, a model used a million times or one used 18,251 times? In our valley scene, the second one contributes more than four times as many triangles.

This read-only Python script ranks evaluated meshes by triangle count multiplied by the number of times they occur in a Blender dependency graph. It counts linked geometry without making a real copy for every instance. Tested on Blender 5.3.0. No add-on installation or third-party packages.

## Run

From this directory, with Blender on your path:

```sh
blender -b --factory-startup --disable-autoexec "/path/to/scene.blend" --python-exit-code 1 -P instance_budget.py
```

Look for the line starting with `INSTANCE_BUDGET `. The rest of that line is JSON. It omits names and file paths. Blender itself may print paths on other lines. Share only the JSON after checking it.

For local troubleshooting, append `-- --names` to the command. The top ten entries now include an example source object for each evaluated mesh. A name can repeat when one object generates several meshes. If several objects share a mesh, only the first name is shown.

## A real scene

In [Back by Morning's valley](https://backbymorning.com/places/valley/), the seven highest entries account for 124,600 of 8,139,308 occurrences (1.53%) but 4,147,002,218 of 5,415,145,372 expanded triangles (76.58%). Those entries are a useful place to start testing lower detail levels for distant objects.

| Example from [the anonymous report](valley-v68.json) | Occurrences | Triangles per mesh | Expanded triangles |
|---|---:|---:|---:|
| First by triangle contribution | 18,251 | 39,483 | 720,604,233 |
| Eighth by triangle contribution | 1,098,864 | 154 | 169,225,056 |

The [scene notes](https://backbymorning.com/press/#in-numbers) give the scale of the environment. The project is an adult visual novel. This repository includes only the utility, a synthetic test and aggregate counts.

## Read the counts

- The graph is evaluated once for the current frame and view layer. Check the reported mode. A background run can still report VIEWPORT. The render may use different subdivision levels or visibility.
- Every mesh occurrence counts, including originals and out-of-camera geometry. The generated subset uses Blender's `is_instance` flag. Non-mesh objects are skipped.
- An evaluated mesh datablock is identified by its pointer for this evaluation only. Two identical independent meshes count separately. Evaluated modifiers can change sharing. Geometry that Blender does not expose as mesh occurrences will not be counted.
- Each polygon with n corners contributes n − 2 triangles. The report sums this once per distinct evaluated mesh and again weighted by occurrences. The second number measures geometric repetition. It cannot predict memory, frame time, draw calls or visible triangles. Profile the actual render before changing assets.

## Check it

```sh
blender -b --factory-startup --python-exit-code 1 -P test_budget.py
```

The test creates a temporary scene, instances a quad twelve times and checks for 24 triangles. Subdivision changes the evaluated total to 96 while the original stays a single quad. Nothing is saved.

MIT. Developed with AI coding assistance.
