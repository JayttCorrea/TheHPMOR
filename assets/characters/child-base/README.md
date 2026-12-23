# Child Base

The shared model for the child characters: body, face, skeleton, army uniforms, hair tool and wand grip in one file.
**Every character is linked to this file, so a change here reaches all of them.**
Open **Child Base.blend** in Blender 5.3. It opens ready to pose; no add-ons or scripts are needed.

![Controls](Controls.png)

## Change the base, and everyone follows

1. Open **Child Base.blend**, make the change, and save.
2. Open a character or a shot. The change is there. If the file was already open, use File, Revert.
3. Only if you **added or removed** a part, bone or collection: close the character files and double-click **Refresh characters.cmd** in this folder. It opens and saves each character once.

| Shared: change it here | Belongs to each character: change it in the character's file |
| --- | --- |
| Shape of the body, face and clothes; expressions | Slider values: height, build, eye size and so on |
| Skeleton, controls and the list of sliders | Colours: the "Colour: ..." sliders on the gear |
| Materials, camouflage, patches, ribbon colours | Which army, which wand |
| The hair tool and the hair material | Hair guides |

What not to do:

- Do not make a shared change in a character's file. It stays in that character only.
- Do not choose "Make Local" on a character. That cuts it off from the base.
- Do not add or delete vertices of the body without keeping a copy of the file. The face shapes and clothes are fitted to them.
- Do not rename or delete a bone or slider that animations use. Adding new ones is safe.
- Do not rename the collections "Child", "Uniform" and "Hair and accessories".
- Do not move or rename the folders child-base, uniform or props/wands. The characters look for them there.

A slider or colour that a character has set for itself keeps its own value when you change that value in the base.

## Animate

Colours: **yellow** is the middle of the body, **blue** is the character's left, **red** is the right, **green** shapes hold sliders.

1. Click a coloured shape. If clicking selects a mesh instead, select "Child rig" and choose **Pose Mode** (Ctrl+Tab).
2. Press **R** to rotate it or **G** to move it. On joints, **R X X** bends the natural way: elbow, knee, finger, or leaning forward.
3. For sliders, click a green shape, press **N**, open the **Item** tab and expand **Properties**.
4. Press **I** with the shape selected to add a keyframe. For a slider, put the mouse over its value and press **I**.
5. Go to another frame, change the pose and add another keyframe.

To undo a pose, select the shapes and press Alt+R and Alt+G. To copy a pose to the other side, use Ctrl+C, then Ctrl+Shift+V.

| Green shape | Sliders |
| --- | --- |
| Smiling face | Blink, Squint, Eyes wide, Lids slant (angry; minus is sad), Happy eyes (closed in an arc), Iris size, Brows up, Brows angry (minus is worried), Mouth open, Mouth narrow, Smile (minus is a frown) |
| Hand | Fist closes the whole hand. Curl bends one finger. Hold wand: see "Wand" |
| Gear | Drag (below), Body, Look and Colour (the character's design), Outfit, Wand |

### Look-at point: where the eyes look

The yellow circle with a cross in front of the face (`look_at`) is one point that **both eyes** aim at. See `Look at point.mp4`.

1. Click it and press **G** to move it. Both eyes follow it exactly.
2. Press **I** to keyframe it. It is not fastened to the head or body, so the eyes stay on the point while the head turns. It does move when you move the whole character object.
3. To put it back, press **Alt+G**. The eyes return to normal.
4. To follow an object, such as a wand: with the point selected, open Bone Constraints, add **Copy Location** and choose the object.
5. The slider **Look at** on the point fades it: 1 = the eyes follow, 0 = they ignore it.

What not to do: do not place it far to the side or behind the character. The eyes stop at the edge of the socket. Turn the head as well.

The older oval in front of the face (`look`) is something else: it moves with the head, and each eye looks slightly outward. While the look-at point is in use, it wins.

### Collarbones that follow the arms

When you rotate an arm, the collarbone moves with it: up to 30 degrees up when the arm is raised, up to 18 degrees forward when it reaches forward.

1. Rotate the upper arm as usual. The shoulder follows by itself.
2. To change the shoulder by hand, rotate its ring. That is added on top.
3. To turn it off, set **Shoulder follows L** or **R** on the gear to 0.

It does not work while you drag the hand box (**Drag: Hand** = 1). Then turn the shoulder ring by hand.

### Effort: clenched teeth, squeezed face, sweat

![Effort face](<Effort face.png>)

Four sliders on the green smiling face:

1. **Teeth**: the lips pull apart and show clenched teeth.
2. **Strain**: the cheeks go up, the brows go down and together, and folds appear.
3. **Sweat L** and **Sweat R**: a drop appears at the temple (0.15) and runs down to the jaw (1). To make it run, keyframe the slider from 0 to 1.

What not to do: do not use Teeth together with Mouth open or Mouth narrow; the teeth are closed. In long loose hair a drop can be hidden behind the hair.

![Expressions](Expressions.png)

Slider values for the expressions above. Sliders not listed stay at 0. They are starting points: change them to suit the shot.

| Expression | Sliders |
| --- | --- |
| Smile | Squint 0.2, Smile L and R 0.8 |
| Happy | Mouth open 0.9, Mouth narrow -0.3, Smile L and R 1, Brows up L and R 0.4 |
| Laughing | Happy eyes 1, Mouth open 1, Mouth narrow -0.4, Smile L and R 1, Brows up L and R 0.5 |
| Content | Happy eyes 1, Smile L and R 0.8, Brows up L and R 0.3 |
| Determined | Brows angry 0.6, Lids slant 0.5, Smile L and R -0.2 |
| Angry | Brows angry 1, Lids slant 1, Squint 0.3, Smile L and R -0.7, Brows up L and R -0.4 |
| Shouting | Brows angry 1, Lids slant 0.8, Mouth open 1, Mouth narrow -0.5, Smile L and R -0.3, Brows up L and R -0.2 |
| Sad | Brows angry -1, Lids slant -1, Squint 0.2, Smile L and R -0.8 |
| Scared | Brows angry -1, Eyes wide 1, Iris size -1, Mouth open 0.5, Mouth narrow -0.2, Smile L and R -0.5, Brows up L and R 0.6 |
| Surprised | Eyes wide 1, Mouth open 0.8, Mouth narrow 0.6, Brows up L and R 1 |
| Bored | Brows angry -0.1, Blink L and R 0.5, Smile L and R -0.2 |
| Smirk | Smile L 1, Smile R -0.1, Brows up L 0.7, Brows up R -0.3, Lids slant 0.4, Squint 0.3 |
| Wink | Blink L 1, Smile L 1, Smile R 0.6, Mouth open 0.3, Brows up L and R 0.3 |
| Effort | Teeth 1, Strain 1, Squint 1, Blink L and R 0.3, Brows angry 0.6, Lids slant 0.35, Sweat L 0.4 |
| Tired | Brows angry -0.7, Lids slant -0.4, Blink L and R 0.6, Smile L and R -0.4 |
| Asleep | Blink L and R 1 |

### Two ways to move arms and legs

The gear has four **Drag** sliders, one for each hand and foot. Only the shapes for the current way are shown.

- **1, drag:** move the box and the limb follows. Best for feet on the ground, or hands holding a broom. The small ball aims the knee or elbow.
- **0, rotate:** turn each joint. Best for swinging, waving and casting.

Legs start at 1 and arms at 0.

### What not to do

- Do not change a Drag slider in the middle of a move. The limb jumps, because the two ways have separate poses. Change it at a cut, or pose the limb again on that frame.
- Do not scale the rig. Use **Body: Height** on the gear.
- Do not animate Body or Look sliders. They are the character's design.
- Do not show or key the bones in the "Technical" group.

Single finger joints and separate eye targets are in Armature Properties, Bone Collections, hidden at first.

## Make a new child

![Five test children made from the base](Children.png)

1. Open **children.json** in a text editor. Copy one of the samples, give it the child's name and change its sliders and colours. Colours are RRGGBB codes.
2. In this folder, run the command below with the name you used:

```
blender --background "Child Base.blend" --python new_child.py -- "Sample B" "../sample-b/Sample B.blend"
```

3. Open the new file. For hair, see "Hair" below. Add glasses to its "hair and accessories" collection and parent them to the **head** bone: select the object, then the rig, choose the head bone in Pose Mode, and press Ctrl+P, Bone.

The tool never replaces an existing file. The new file stays linked to the base. Do not use File, Save As on Child Base.blend to make a child: that makes a separate copy.

## Army

In children.json, "army" can be "Chaos", "Dragon" or "Sunshine": it sets the patch, the ribbon and Dragon Army's glove. Without it, the child wears the Chaos uniform. For a finished child, use the gear slider **Outfit: Army**: 0 Chaos, 1 Dragon, 2 Sunshine. More in ../uniform/README.md.

## Wand

Every child carries a wand, hidden at first. In children.json, "wand" names one from ../../props/wands/Wands.blend; without it the child has the plain wand.

![How the hand holds the wand](Wand%20hold.png)

The wand crosses the palm from the heel of the hand to the first finger. The first finger and the thumb lie along it; the others curl around it.

1. Click the gear and set **Outfit: Wand** to 1. The fingers take the hold by themselves. Leave **Fist** at 0.
2. To aim forward, bend the arm a little, then tip the wrist toward the little finger, about 25 degrees, until forearm and wand are nearly in line. Do not let the hand hang down from a raised arm.
3. To move only the wand in the fingers, use the **yellow ring** on it.
4. To pose the fingers yourself, click the hand shape and set **Hold wand** to 0.
5. To change hands, on one frame set **Wand: Right hand** to 0 and **Wand: Left hand** to 1, and key both. The fingers follow. To make the change sudden, press T over the keys in the Dope Sheet and choose Constant.
6. To drop or throw it, set both to 0 and move the yellow ring. The wand then jumps back near the character's side, so on that frame place the ring where the hand was.

To change the hold for everyone, in Child Base.blend:

1. Select "Child rig". In the Action Editor, choose the action **Wand hold**. Go to frame 10. Frame 0 is the open hand.
2. Show the finger joints (Armature Properties, Bone Collections, Finger joints), pose them, and press I. Do this for both hands. Keep Outfit: Wand at 0 meanwhile, or the bends count twice.
3. Unlink the action (the X beside its name), press Alt+R on the finger joints, and save.

What not to do: do not key a value between 0 and 1 for the hands unless you want the wand to float between them.

## Hair

![Guide curves and the hair they make](Hair%20guides.png)

Finished characters: the 28 pupils named in the Chapter 78 battle, each in its own folder beside this one, such as ../draco/Draco.blend. ../Cast.png shows them all.

Words used here: a **lock** is one strand of drawn hair. A **guide** is the curve inside a lock; the lock follows it. The **root** is the end on the head and the **tip** is the free end.

### Change the shape

1. Open the child's file. In Object Mode, click a guide curve on the head. Each object is one group: fringe, sides, back and so on.
2. Press Tab. Click a point and press G to move it. The hair follows.
3. To make one lock thicker or thinner, select its points and press Alt+S.
4. To add a lock, put the pointer over a lock, press L, then Shift+D, and move the copy.
5. To remove a lock, press L over it, then X, Vertices.
6. Press Tab to finish.

Hard to see the guides? Hide the "Hair" object with the eye in the Outliner while you work.

### Sliders

In Pose Mode, click the ball beside the top of the head (the bone "hair"). The sliders are in the sidebar (N), Item, Properties. Press I over a slider to key it.

| Slider | Use |
| --- | --- |
| Swing back, Swing side | Push the hair back, forward or sideways. Animate these |
| Wind | Flutter by itself. About .25 for a walk, .6 for a fast broom |
| Wind frames | Length of one flutter. For a loop, use the cycle length, or a number that divides it exactly |
| Curl, Curl size | How wide and how long the curls are. Style, not animation |
| Lock width | All locks thinner or thicker. Style, not animation |
| Clearance | Space kept between the hair and the shirt |

For the fast broom ride, start with Swing back .8 and Wind .6. The base cycles do not move the hair sliders by themselves.

### Change the colour

In Pose Mode, click the gear: **Colour: Hair**, **Hair shade** and **Hair shine**. All other colours of the character are there too. In children.json, write "Hair": "light/shade/shine".

### Harry's scar

A branching bolt with a soft red outline; the inside is Harry's own skin. Only Harry has it; it is in `../harry/Harry.blend` and shows in every scene with Harry.

1. To change the shape: select **Harry Scar**, press Tab and move its points. Turn on snapping to faces (Face Project) so they stay on the skin. **Alt+S** makes a point wider or narrower. The red follows by itself.
2. To make it fainter: select **Harry Scar glow**, then Object Properties > Custom Properties > **Glow** (1 = normal, 0 = gone). It can be keyframed.
3. To change the colour: material **Scar glow**, node **Colour**.

What not to do: do not run `scar.py -- again` after changing the shape by hand. It draws the scar again from its own points.

### Give hair to another child

- Quick: in children.json, add "hair" with the name of any finished character, such as "hair": "Ron", and a "Hair" colour. Make the child, then edit the guides.
- New style: in hair.py, find STYLES, copy a line, give it a new name and change its numbers. The numbers are explained inside each building block, higher up in the file:

| Building block | Makes |
| --- | --- |
| short | Short hair with or without a parting. "tips" says how far down it reaches at each angle around the head |
| cropped | Very short hair all over: coils or bristles |
| parted_long, fringed_long | Loose hair, with a parting or a fringe. "end" is the height of the tips, "volume" the fullness |
| tied, with plait or tail | Hair combed flat to a tie, then plaits, pigtails or a ponytail |

Combed-flat locks do not swing, so they stay on the head. To hold any lock like this, select its points in Edit Mode and set Mean Tilt to 57 degrees in the sidebar (N), Item. Set it to 0 to let it swing.

### What not to do

- Do not edit or apply the "Hair" object. It is made from the guides.
- Do not turn a lock around: the first point must stay on the head.
- Do not delete the hidden "Hair keep-out" object. It keeps the hair outside the shirt.
- Do not run new_child.py again to change a finished child. It starts from the first version of the hair, without your edits.

## Use a child in a shot

1. File, Link, open the child's .blend, Collection, choose the child's name.
2. Object, Library Override, Make.
3. Select its rig and pose it. Every linked child poses separately.

If a character looks like the plain base child just after linking, save the shot and use File, Revert.

## Base cycles: idle, walk, run and broom riding

Open **Child Cycles.blend** and press Space. The videos are in the **cycles** folder. These belong to the shared base, so every child can use them.

| Action | Frames at 24 per second | Moves forward per cycle, at 1.45 m tall |
| --- | --- | --- |
| Base Idle | 96 (4 seconds) | 0 |
| Base Walk | 24 (1 second, two steps) | 0.72 m |
| Base Run | 16 (2/3 second, two steps) | 1.40 m |
| Base Broom Hover | 72 (3 seconds) | 0 |
| Base Broom Cruise | 48 (2 seconds) | your choice |
| Base Broom Fast | 24 (1 second) | your choice |
| Base Broom Side Idle, both legs on the left | 96 (4 seconds) | 0 |
| Base Broom Side Cruise, both legs on the left | 48 (2 seconds) | your choice |

The character stays in place. The distance grows with height: multiply it by the child's height and divide by 1.45.

Words used here: an **action** is one saved animation. A **key** is a saved pose on one frame. The **Dope Sheet** is the editor that shows keys as dots.

### Choose a cycle

1. Select "Child rig". Open a Dope Sheet and change its mode from Dope Sheet to **Action Editor**.
2. Choose the action from the menu in its header. If nothing moves, choose "Child rig" in the slot menu beside it.
3. Set the scene's End frame to the number in the table.
4. For broom riding, turn on the **Broom** collection in the Outliner (the eye and the camera). Turn it off for the others.

### Change a pose

1. In Pose Mode, go to a frame that has keys. The named markers say what each pose is, such as "Left foot lands".
2. Move or rotate a coloured shape and press **I**.
3. If you changed frame 1, make the same change on the last key, one frame after the cycle ends (frame 25 for the walk). Otherwise the loop jumps.

### Change the speed

1. Go to frame 1. With the mouse over the Action Editor, press **A** to select all keys.
2. Press **S** and type a number: 0.8 is faster, 1.25 is slower. Press Enter.
3. Set the scene's End frame, and the action's own range in the side panel (N, Action), to the new length.

### Change the stride

1. The blue and red boxes at the feet set the stride. On the frame where a foot lands, move its box further forward; where it leaves the ground, further back by the same amount.
2. Move the keys in between by a share of that, so the foot slides back evenly while it is on the ground.
3. Lower the hips a little if a leg becomes fully straight.

### Change a broom ride

![Joints of the five rides](Broom%20joints.png)

What makes it look like sitting and not standing: the seat rests on the handle, the thighs are close to level, the knees are bent, and the back leans forward only as much as the speed needs. The front of the broom points up a little when slow, and level when fast.

The broom follows the character's **Ground** shape, so moving or tipping that moves both. The circle at the front of the handle, "Broom control", moves only the broom. The hands do not follow it: move the hand boxes too. If you raise or lean the body back, check that the hands still reach the handle: a child's arms are short.

### Use a cycle on another child

1. Open the child's file. File, Append, choose Child Cycles.blend, then Action, then the cycle. For broom riding, also append Collection, Broom, and parent "Broom control" to the child's rig (bone: root).
2. Choose the action as above.
3. To travel through a scene, parent the rig to an Empty and animate the Empty.

### What not to do

- Do not key every frame. A few poses are easier to change, and Blender fills in the rest.
- Do not delete the last key of a cycle. It closes the loop.
- Do not change the Drag sliders inside a cycle.
- Do not run several renders at once. It can freeze the computer.

### Make the videos again

From this folder, in PowerShell. It uses the graphics card, runs one Blender at low priority on 3 processor threads, and stops at the time limit in seconds. Repeat the first command for each cycle, then join.

```
.\render_gently.ps1 -Blend "Child Cycles.blend" -Script render_cycles.py -Rest pictures,"Base Walk" -Limit 120
python join_cycles.py pictures cycles
```

The join needs Pillow and ffmpeg, and the pictures of all four cycles. Delete the pictures folder afterwards.

## Face proportions

![Guide lines](Face%20guides.png)

The top of the head to the chin is divided at 1/2 (upper lid and ear tops), 3/4 (nose and ear bottoms) and 7/8 (just under the mouth). Keep to these lines when changing the face in build.py.

## Files

| File | Purpose |
| --- | --- |
| Child Base.blend | The finished base |
| look_at.py, Look at point.mp4 | Adds the look-at point to a base that does not have it; a short film of it |
| effort.py, Effort face.png | Adds teeth, strain and sweat to a base that does not have them; the face on nine pupils |
| shoulder.py | Makes the collarbones follow the arms, in a base that does not have it yet |
| scar.py | Harry's scar |
| Refresh characters.cmd, refresh.py | Open and save every character once, after a part was added to the base |
| rig.py, shared.py | Build Child Base.blend from ../uniform/Uniform.blend, then add what all characters share |
| new_child.py, children.json | Make a new child; the 28 named pupils are characters, the samples are tests |
| hair.py, Hair guides.png | Hair styles and the tool that turns guides into hair |
| Child Cycles.blend, cycles.py | The four base cycles, and the script that first made them |
| cycles folder, Broom joints.png | Videos of the cycles; the joints of the broom rides |
| render_cycles.py, join_cycles.py, render_gently.ps1 | Make the videos |
| Child Base v3.blend, build.py | The plain body mesh and its builder |
| Face guides.png, Wand hold.png | The face against its guide lines; the hand joints while holding the wand |
| render_toon.py, Toon.png | Pictures of the plain body mesh |

To rebuild after changing the body or uniform, run this from this folder. It refuses to replace a file, so choose a new name.

```
blender --background "../uniform/Uniform.blend" --python rig.py -- "Child Base new.blend"
blender --background "Child Base new.blend" --python shared.py
```

This starts from the plain body, so changes made by hand in Child Base.blend are not in it. Normally, edit Child Base.blend instead.

Not included yet: glasses, teeth for an open mouth, tongue, mouth shapes for speech, and moving cloth. The shirt tail and thigh pockets look stiff in a deep crouch.
