# Spells of the pilot

Every spell looks different and is made with particles and real lamps. Each one is cast in its own Blender scene.

| File | What it is |
| --- | --- |
| Spells.png | All spells on one page |
| All spells.mp4 | All spells one after another. Their names are subtitles you can switch on |
| videos/ | One video for each spell |
| Stupefy.blend, Somnium.blend and so on | The scenes. Open one in Blender 5.3 and press the space bar |
| spells.py | The recipe of every spell |
| magic.py | The tools: particles, flashes, streaks, lightning, rings, fighting stance |
| magic_light.py | Lets people, ground and trees take the colour of a lamp. Already done; needed again only for new materials |
| clips.py | Makes the videos and the overview from drawn frames |

## Where the looks come from

The book names these spells in the battle of Chapter 78. It describes only some of them: the red bolt of Stupefy, the sparkling wall of Prismatis, the fire of Inflammare, the glowing blade and the purple sunlight. The other looks are our own design.
Quiescus and Steleus are in the book's duel but not in our storyboard, so they are not here. Harry's sunlight is a potion, not a spell.

## Change a spell by hand

1. Open its .blend file.
2. Particles: click an object called "... sparks" and open the Particles tab. Number is how many, Lifetime how long, Normal how fast, Scale how big.
3. Lamps: click a "Flash ..." lamp and open its Light tab. Color and Power. The Power has keyframes: a flash is on for only a few frames.
4. Glow: click a "Glow ..." object. Object tab, Viewport Display, Color is the colour; its Alpha is the strength.
5. Camera: move "Look here" (what it points at) and "Sharp here" (what is in focus).
6. Save, then draw the frames:

```
blender --background Stupefy.blend --python ../../../episodes/pilot/animatic/film.py -- FRAMES_FOLDER 1
python clips.py FRAMES_FOLDER
```

## Rules

1. The wand points at the target from the moment the spell leaves it.
2. A flash is light, never a drawn star: white-hot in the middle, soft colour around it, gone in a few frames.
3. Who casts in a fight stands in a fight: feet wide, knees bent, weight forward (`fight` in spells.py).

## What not to do

- Do not run spells.py for a spell you changed by hand. It makes that scene again and your changes are lost.
- Do not draw only every second frame. The particles need every frame, in order.
- Do not draw two spells at the same time. It slows the computer down.
