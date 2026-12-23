# Wands

One base wand, and the wands the books describe. Open **Wands.blend** in Blender 5.3.

![The wands](Wands.png)

![In the characters' hands](Wands%20in%20hand.png)

How to show, aim, pass and drop a wand: ../../characters/child-base/README.md, "Wand".

## Change all wands at once

All wands use the same shape and the same detail tool.

1. Click any wand, press Tab and edit the shape. All wands change. Press Tab to finish, and save.
2. For the detail tool, open Geometry Nodes and edit "Wand details".
3. Characters and shots show the change when you open them.

## Change one wand

Click it and open Modifiers (the wrench), "Wand details".

| Slider | Use |
| --- | --- |
| Length in inches | Real length. The handle keeps its size |
| Thickness, Bend | Shape of the wand |
| Twist | A ridge that winds around the shaft |
| Chips, Scratches | Wear |
| Core showing | White hairs out of the tip |
| Wood, Handle | Colours |

## Add a wand

1. In the Outliner, right-click the collection "Plain wand" and choose Duplicate **Linked**. Rename the new collection and the wand.
2. Change its sliders.
3. In ../../characters/child-base/children.json, add "wand" with the collection's name before you make the child. For a finished character: File, Link, the new collection; then select the object "... Wand" and choose it in Object Properties, Instancing.

What not to do:

- Do not apply the "Wand details" modifier, and do not make the mesh single-user. The wand would stop following the base.
- Do not scale a wand. Use Length in inches.

## What the books say

This book means *Harry Potter and the Methods of Rationality*. "Original" means the seven novels. Facts marked * were checked at the [Harry Potter Lexicon](https://www.hp-lexicon.org/thing/wands/), not in the novels themselves; facts marked + are as far as we know, not checked yet.

| Wand | This book | Original | Our choice |
| --- | --- | --- | --- |
| Harry | Holly, 11 inches, phoenix feather (chapters 54, 86); tiny scratches and smudges (91) | The same*, supple* | Pale wood, light wear |
| Hermione | Vinewood, 10 3/4 inches (122) | Vine, dragon heartstring* | Warm brown, a twist like a vine |
| Draco | Not described | Hawthorn, 10 inches, unicorn hair, fairly springy* | Dark reddish wood |
| Ron | Not described | Charlie's old wand*, ash*; chipped, unicorn hair showing+ | How much wear; length 11 inches |
| Neville | Not described | His father's old wand*; wood and length unknown | Dark worn wood; length 11 inches |
| Everyone else | Not described | Nothing found | The plain base wand |

The handle shape is our own. Do not copy the film wands: they are separate designs with their own rights.

Not made, because they are not in the pilot: Dumbledore's (15 inches, dark grey, chapters 57 and 119) and Voldemort's (yew, 13 1/2 inches, phoenix feather, chapter 107).

## Files

| File | Purpose |
| --- | --- |
| Wands.blend | The wands |
| build.py | Made the first version. Not needed for changes |
