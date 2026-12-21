# Pilot students • REV0

Open **Students.blend** in Blender 5.3. No add-ons, downloads or scripts are required to pose the saved file. Press F12 for the studio lineup. Lineup.png is a smaller review render. From left to right the students are Neville, Harry, Hermione, Draco and Goyle.

Each student has a collection. The studio is separate. In a shot, use File → Link → Students.blend → Collection and choose a student. Make a library override for posing. The lineup positions are offsets on the five pose objects. Reset the chosen object's location for a centred shot. Keep its scale.

## Make an edit

- **Pose one person.** Select the object ending in “| Pose” in that collection. Enable viewport overlays. Enter Pose Mode, select Forearm.L, then press R to rotate it. Use Alt+R on that bone to reset. The same control names work on everyone. The rig is forward kinematics. Eye and Brow rotate, Smile moves locally along Y in very small increments, Jaw scales locally along X. Clearing the entire pose also clears the face proportions. Save a copy before experimenting.
- **Edit everyone.** Change Field coat in Edit Mode. All five coats share mesh data. The common skeleton also shares edits made in armature Edit Mode. Pose Mode is independent. The camouflage pattern is in the 344B49 material. Edits to a material affect everyone using that material.
- **Customize one student.** For a unique garment, make its mesh single-user before editing geometry. To recolor one garment, assign a new material in its object-linked slot. For a new extra, duplicate an existing collection with linked data, then check the parent and Armature modifier targets. Alternatively add a row to cast.json with a unique name and rebuild.
- **Inspect the source.** The Base object's non-destructive mask hides anatomy under the uniform. Hair, glasses and costume parts are separate. The diamond, sunburst and triangle identify Chaos, Sunshine and Dragon. Badge shapes, colors, hair, complexion, proportions and nominal heights are provisional design choices. Height controls body scale in metres before hair and head adjustments.

## Regenerate in a separate folder

Run `python rebuild.py` here in the project. It reads the original ZIP from external/characters, builds in a new temporary review folder, reopens the result, checks it and prints the path. Save work you want to keep outside the temporary directory. Obtain missing sources with `python download_assets.py` at the repository root.

For a standalone copy, run `python rebuild.py --base "path/to/human_base_meshes_v1.4.1.zip"`. An extracted human_base_meshes_bundle.blend also works. Set `--blender "path/to/blender"` if necessary. Use Blender 5.3 and Python 3.9 or newer.

Edit cast.json for the roster. Colors are six-digit hex values. Choose crop, tousled, curls, sweep or short for style and Chaos, Sunshine or Dragon for army. Width, face and jaw are multipliers. Brow uses radians and smile is a small displacement in source units. Keep proportions near the supplied examples. build.py controls garment shapes, masks, skin weights and the studio. Direct Blender edits are independent of the generator. Compare the new build before replacing hand-edited work.

## Source and checks

Blender Studio [Human Base Meshes v1.4.1](https://www.blender.org/download/demo-files/), CC0, GEO-body_male_stylized, registered in download_manifest.json. All five use the same 12,502-vertex source, adapted through masking, rigging and proportion changes. Clothing, eyes, hair, accessories and materials are project additions generated locally with Blender Python. No external textures or linked libraries are required. No Astra pass has been applied.

verify.py checks rig targets, team badges, linked parts, shared coat edits and separate forearm poses in memory. The initial five share 48 mesh datablocks and one 24-bone armature. The studio render and basic poses were checked. This is a layout rig. Finger articulation, blinking, full facial expressions, final likenesses, glove and potion eyewear, cloth simulation and extreme contact poses remain future work. Check shoulder, knee, hair and belt clearance before using deep poses.