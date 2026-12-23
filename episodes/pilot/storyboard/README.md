# Pilot storyboard

![Storyboard](Storyboard.png)

16 scenes, 46 pictures. How they are arranged, and how the camera will move, is in [Composition.md](Composition.md). What happens in each scene, and what it needs, is in [Scenes.md](Scenes.md).

| File | What it is |
| --- | --- |
| Storyboard.png | All pictures on one page |
| pictures/ | Each picture alone, 1280 x 720 |
| Scene 01.blend to Scene 15.blend | The Blender scenes. "b", "c" and so on are the next pictures of the same scene |
| glasses.py, Green glasses.png | Makes the green see-through safety glasses and the single acorn in Placeholders.blend. To change them by hand, open Placeholders.blend instead; every scene follows. How green: material **Green glass**, node **Glass colour**. Do not run glasses.py after changing them by hand: it makes them again |
| forest_look.py | The greens of the forest and the fog, for all scenes at once. The numbers are at the top: where the fog starts (15 m from the camera), where only fog is left (36 m). By hand: open Placeholders.blend and change the node group "Forest fog" |
| spells.py | The look of all spells and of the glowing sword, for all scenes at once. Colours, length and curl are at the top. By hand: open Placeholders.blend and change the collections "Spell red", "Spell trail red" and so on. Do not run spells.py after changing them by hand: it makes them again |
| Placeholders.blend | 48 simple stand-in shapes: trees, spells, shields, glasses, cauldrons and so on |

The characters are linked to assets/characters and the shapes to Placeholders.blend. Change one there and every scene follows.

## Change a picture

1. Open its scene file in Blender 5.3.
2. Move the camera, a shape or a character. To pose a character, click its rig and choose Pose Mode. Controls are explained in assets/characters/child-base/README.md.
3. Save, then in this folder run the two commands below. The first draws the picture; the second puts all pictures on the page again (it needs Python with Pillow).

```
blender --background "Scene 05.blend" --python draw.py
python sheet.py
```

Titles, texts and camera moves are in the lists at the top of sheet.py. Seconds come from ../animatic/lines.txt. Orange arrows are in pictures/arrows.json: start and end of each arrow, from 0 to 1 across and up the picture.

## Change the focus

Click the camera, open its Camera tab and find Depth of Field. **Focus Distance** is how far away things are sharp. **F-Stop** is the amount of blur: smaller means more. Then save and draw the picture again.

## Movement

24 of the scenes also hold the movement of the timed video; the 21 newest do not move yet. Frame 0 is the storyboard picture: change that frame for the picture, and see [../animatic/README.md](../animatic/README.md) for the movement.

## What not to do

- Do not run pictures.py for a scene you changed by hand. It builds that scene again from the script; your changes and the movement are lost.
- Do not rename the collections in Placeholders.blend. The scenes look for them by name.
- Do not use these shapes in the final film. They are only there to judge the story and the camera.

## Good to know

- Extra soldiers are the named pupils. Nobody new was made. Dragon has only seven, so some are seen in both halves of the army.
- Which pupils stand in which half of an army is our choice where the book does not say.
- The expressions, places and camera angles are first proposals.
