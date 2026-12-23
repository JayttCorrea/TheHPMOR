# Timed video of the pilot

The storyboard, moving: camera, focus, spells and subtitles, with the planned length of every picture. It is a test to judge story, timing and camera. It has no music yet, and no other sound.

| File | What it is |
| --- | --- |
| Pilot video.mp4 | Watch this one. There are no words in the picture: subtitles are a setting of the player |
| Pilot video.en.srt | The English subtitles, made from lines.txt. Keep it next to the video, with the same name |
| scenes/ | One video for each scene, each with its own .srt |
| lines.txt | **Words, times and length of each picture. Change them here** |
| shots.py | What moves in each picture |
| moves.py, film.py, join.py | The tools: add movement, draw frames, make the video |

The movement is inside the storyboard scenes (../storyboard/Scene 01.blend and so on). Frame 0 is the storyboard picture; the film starts at frame 1, at 24 frames per second.

## Switch the subtitles on or off

1. Open the video in a player such as VLC.
2. Choose Subtitle > Sub Track > English, or Disable.
3. If the player shows no track, load Pilot video.en.srt by hand.

What not to do: never draw the words into the picture. Another language is one more .srt file, for example Pilot video.pt-BR.srt.

## Change words or times

1. Open lines.txt and change them.
2. In this folder, run the command below. It takes about a minute. The frames are in private/animatic frames, which is not on GitHub.

```
python join.py "../../../private/animatic frames" 12
```

Making a picture **shorter** works at once: the end is cut. **Longer** holds the last frame, until you draw new frames.

## Change a camera move by hand

1. Open the scene in Blender and press Space to play it.
2. Three helpers move the camera. Click one, go to a frame, press G to move it, then K and choose Location:
   - **Camera place**: where the camera is.
   - **Look here**: what it points at.
   - **Sharp here**: what is in focus.
3. The lens and the amount of blur (F-Stop) are on the camera's own tab. The tilt is the camera's Z rotation.
4. Save. Move the scene's old folder out of "private/animatic frames", or the old frames are kept.
5. Draw the frames, then run join.py as above.

```
blender --background "../storyboard/Scene 05.blend" --python film.py -- "../../../private/animatic frames" 2
```

## What not to do

- Do not run moves.py for a scene you changed by hand. It replaces all movement with what shots.py says.
- Do not run pictures.py (in the storyboard folder) without running moves.py after it. It builds the scene again without movement.
- Do not move anything on frame 0. It is the storyboard picture.
- Do not draw several scenes at the same time. It can freeze the computer.

## Good to know

- The 21 newest pictures have no movement yet. They are shown as stills that come slowly closer.
- Quick quality: 960 x 540, 12 pictures a second, bodies less smooth than in the storyboard.
- People walk, run and fly with the base cycles, blink and breathe. Other actions are single poses: nobody swings an arm, and falls are stiff.
- Subtitles are our own short words, not quotations. Other languages wait until the English is approved.

## Rules for every scene (project lead's corrections)

1. A spell goes in a straight line out of the wand, and the wand points at the place it hits. In `storyboard/pictures.py` use `child.cast('Spell yellow', place)`: it aims the wand and fastens the spell to it. Do not place a spell by hand next to a wand.

Only one scene changed? `python join.py FRAMES_FOLDER 12 02` makes just that scene's video.

2. Locking a glove looks like putting on a ring: the soldier gives the left hand, Draco holds it from below and points the wand at the padlock. In `storyboard/pictures.py` use `put_hand`, `fingers` and `point_wand` (see scene 02).

3. Eyes aim at what the character looks at. In `storyboard/pictures.py` use `child.look(place)`; in a finished scene file, move the yellow look-at point of the character.

4. Hard effort shows in the face: clenched teeth, squeezed face, a drop of sweat. In `storyboard/pictures.py` use `child.face('effort', Sweat_L=.4)`; in a finished scene file, use the sliders Teeth, Strain and Sweat. Used in scenes 2, 10 and 13.

5. Things that are held lie in the hands, never beside them. In `storyboard/pictures.py` use `child.cup('Acorn')` for a small pile in both hands. Used in scenes 3 and 6.
6. Goggles shown with the hands: each hand makes a ring around an eye, thumb under the eye towards the nose, first finger over the eyebrow, the other fingers open. In `storyboard/pictures.py` use `child.goggles()` after you turn the head; it works for every child. To change the shape, edit `GOGGLES` in `storyboard/stage.py`. Used in scene 5.
7. Someone who flies is never still. In `shots.py` use `s.fly('Tess', path)`: the child follows the path, faces where it flies and leans into the turns. `s.search('Tess', (time, x, y, z), ...)` makes the child look from place to place: the eyes jump first, the head follows. A guard looks away from the friends. Used in scene 3.
8. The fog never covers the people. It starts 15 m from the camera (`storyboard/forest_look.py`).
9. Someone who searches with a wand points it where the eyes look: add `wand=True` to `s.search(...)`. Used in scene 3.
10. A spell is not a glowing bar. It is a small ball of magic that leaves the wand, flies to the target with curling wisps and sparks behind it, and is gone. In `shots.py` use `s.spell('Spell red', start, seconds)`. To change the look, see `storyboard/spells.py`.
11. The wand points at the target during the whole cast. If the target moves, add `s.track('Nott', 'Neville', start, end)` after the movement of both. Used in scene 9.
12. Subtitles are a setting (.srt), never part of the picture.
13. Chaos wears the green glasses when Dragon sees them (scenes 3 to 5) and when the light comes (11 and 12). In between they are in the pockets.
