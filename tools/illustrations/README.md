# Exercise illustrations

The pictures in `img/ex/` are rendered here: a clay mannequin and its equipment, built from code and rendered with
Blender (Cycles) through the `bpy` Python module. One picture per exercise serves every theme: the parts that take the
accent colour (plates, dumbbells, kettlebells, weight stacks) are drawn light grey, and their mask (`<id>.m.webp`)
lets the app tint them with the theme's accent (CSS `mix-blend-mode: multiply`, see `.art` in `css/style.css`).

- `rig.py`: the mannequin's joints from a pose (pelvis, torso lean, hand and foot targets, bones of fixed length, IK).
- `body.py`: the joints as a smooth body (signed distance field, marching cubes).
- `scene.py`: the Blender scene, camera framing, light, shadow catcher; writes `<id>.png` and `<id>_acc.png`.
- `kit.py`, `kit2.py`: equipment (barbell, dumbbell, kettlebell, benches, cable stations, machines, cardio…).
- `ex.py`: 30 exercises posed by hand; `tpl.py`: about 80 movement templates with variants;
  `cls.py`: maps every free-exercise-db exercise (name, equipment) and the 29 extra machines to a template.
- `build2.py preview|final <ids|all|shard:k/n> [out]`: render; `pack.py <renders> <app root>`: write `img/ex/` and `js/art.js`;
  `sheet.py`: contact sheets for checking.

Run it with GitHub Actions → *Illustrations* (`mode`: preview or final): 20 jobs render in parallel and push the result
to the branch `art-preview` or `art-final`. Locally: `pip install bpy==5.3.1 scikit-image pillow` (Python 3.13) and
`FEDB_JSON=…/exercises.json` (free-exercise-db's `dist/exercises.json`).
