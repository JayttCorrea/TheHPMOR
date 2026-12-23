# Army uniforms

The Chapter 78 uniforms. All three armies wear the same camouflage, as in the book; the patch, the ribbon and Dragon Army's glove tell them apart.

![The three armies](Armies.png)

| Army | Patch | Ribbon | Also |
| --- | --- | --- | --- |
| Chaos Legion | Hand about to snap its fingers | Red | |
| Dragon Army | Flame | Blue | Padlocked glove on the left hand |
| Sunshine Regiment | Smiley face | Yellow | |

**From the book:** the camouflage, one small breast patch with the army's name and sign, the three signs, and ribbons as each army's choice (chapters 29 and 30); Dragon's left-hand glove with a dangling strap and a padlock (chapter 78). **Our choice:** all colours, the ribbon on the left arm, the leather and brass, and the lettering.

## Use

In Pose Mode, click the gear. The Outfit sliders are in the sidebar (N), Item, Properties. Press I over a slider to key it.

| Slider | Use |
| --- | --- |
| Outfit: Army | 0 Chaos, 1 Dragon, 2 Sunshine |
| Outfit: Uniform | 1 uniform, 0 T-shirt and shorts |
| Outfit: Ribbon, Outfit: Patch | 0 takes it off |
| Outfit: Glove | Dragon Army only. 0 shows the bare hand, for the time before the gloves are made |
| Outfit: Padlock | Dragon Army only. 0 when the glove is unlocked. For a falling padlock, copy the Padlock object and animate the copy |

## Put a character in another army

Set the gear slider **Outfit: Army**: 0 Chaos, 1 Dragon, 2 Sunshine. The patch, the ribbon and the glove follow. For a new child, add "army": "Dragon" to children.json in ../child-base.

## Change the look for everyone

The army parts are in ../child-base/Child Base.blend. Change them there and save; every character follows.

- **Patch picture:** save a square picture, with the circle touching all four edges, over the one in the textures folder. Words for an AI picture tool are in Patch prompts.md.
- **Ribbon colours:** Shader Editor, material "Ribbon", the colour boxes named after each army.
- **Glove:** materials "Glove leather", "Glove strap" and "Padlock"; shapes "Dragon glove", "Glove strap" and "Padlock" in Edit Mode. Set Outfit: Army to 1 to see them, and back to 0 before you save.

## What not to do

- Do not run make_patches.py after replacing a patch picture with your own. It draws over it.
- Do not parent the padlock to something else. It moves with the strap already.
- Do not expect the padlock to clear the sleeve when the wrist bends back very far, as in the cycle Base Broom Side Idle. Bend the wrist less, or set Outfit: Padlock to 0.

## Files

| File | Purpose |
| --- | --- |
| Uniform.blend, build.py | The uniform on the plain body, and its builder |
| armies.py | The army parts of the shared base; used by ../child-base/shared.py |
| textures, make_patches.py | The patch pictures; the script that drew Dragon and Sunshine. The Chaos patch was made with Google Gemini |
| Patch prompts.md | Words to make the patches with an AI picture tool |
| render_toon.py, Toon.png | Picture of the uniform on the plain body |
