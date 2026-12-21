# Hogwarts grounds • REV0

Open **Grounds.svg** in a browser for the labelled map or in a vector editor to change the artwork. Open **Grounds.blend** in Blender 5.3 for a metre-scale layout. Both files work independently without downloads. This is a spatial study for wide shots. Trees, paths and buildings are stand-ins.

## Explore and edit

- Press Numpad 0 to leave camera view. Select a building by name in the Outliner. Use G then X or Y to slide it across the map. Roofs and walls are separate, so select both when moving a building. Use Tab to edit a path. In a canopy mesh use Tab, hover a tree and press L to select that tree.
- Atlas is the default camera. Select From the lake or Forest study in 07 Views and press Ctrl + Numpad 0 to switch. Render with F12. Toggle overlays with Shift + Alt + Z or the viewport overlays button to inspect the clearing guides. The boat route is a guide hidden at render time.
- The map spans 2,100 by 1,500 m. In grounds.py coordinates start at the upper left and increase right and down. Blender X = map x − 1000 and Y = 810 − map y. Lake level is Z = 0. The castle plateau is 52 m high. Grid spacing is 5 m.
- A, B and C are candidate staging areas for the duel, potion and chase. Their centres in Blender XY are (570, 295), (810, 435) and (850, 105). The forest continues beyond the frame.

## Design decisions

See the [map catalog](../../../resources/hogwarts-maps.md) in the repository. Rowling’s sketch informs the pitch, drive, hut, Willow and greenhouse relationships. LukeGki informs the lake bend, village approach and station crossing. Mize places the entrance west and the Lexicon’s interpretation places it north. We leave compass orientation open. Up means toward the entrance from the courtyard. Dimensions, coastline, paths, tower forms and staging areas are project proposals. The decorative lines in the SVG do not measure elevation.

The castle is a silhouette and footprint only. Future interiors can use separate sets connected by entrances, with impossible distances, stairs and room arrangements. No room or floor needs to fit this shell.

## Rebuild safely

Copy the three Python files to a fresh empty folder. Open a terminal there. Edit grounds.py for shared geometry. For example, increase the first clearing radius from 75 to 90 to widen the duel area. Text positions and decorative marks live in draw.py. Terrain and camera settings live in build.py.

    python draw.py
    blender --background --factory-startup --python-exit-code 1 --python build.py

On this Windows workstation use the following PowerShell command for the second line if Blender is outside PATH.

    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python-exit-code 1 --python build.py

Use a separate Blender process. The builder starts with an empty scene and refuses to replace a blend file. The drawing script writes Grounds.svg. Direct edits to either output stay in that file. Compare regenerated files with the originals and preserve manual work before replacing them.