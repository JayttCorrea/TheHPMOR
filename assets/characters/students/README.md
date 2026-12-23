# Pilot students • Textured character library

Open **Students.blend** in Blender 5.3. No downloads or add-ons are required to open, pose or render the saved file. Its nine editable source PNGs are packed into the Blender file. Press F12 for the lineup. From left to right the students are Neville, Harry, Hermione, Draco and Goyle.

## Editing and reuse

- Select a student's object ending in “| Pose” to pose them. Each student has their own pose and shares the common 24-bone armature. The lineup positions are offsets on these objects. Reset the chosen object's location for a centered shot.
- Garment meshes have open boundaries and a single surface. Coat, sleeves, trousers, collar, belt, trim and boots have no caps or Solidify modifier. Buttons and badges are flat surface details. The source body's fused clothing is hidden beneath the outfit.
- The five students share the same child mesh and garment geometry. Editing Field coat in Edit Mode changes all five. For a unique shape, make its mesh single-user.
- Facial details are painted on UV-mapped sheets fitted to the existing head. Eye.L, Eye.R, Mouth and Nose detail are separate layers. Each eye has its own texture control. The original head shape is retained, and glasses are a separate accessory.
- Hair uses a thin scalp sheet and curved hair cards. All five styles share two grayscale RGBA strand textures and vary shape and color. Alpha exposes the strand tips and gaps.

## Animate expressions

Select a student's Pose object. In Object Properties → Custom Properties, set Eye L, Eye R or Mouth to the state number. Keyframe each property by placing the mouse over its value and pressing I. Use Constant interpolation for sprite changes.

| State | Eye L / Eye R | Mouth |
| --- | --- | --- |
| 0 | Open | Smile |
| 1 | Blink | Open |
| 2 | Squint | Frown |
| 3 | Glance | Surprise |

Each control drives the horizontal UV offset of a four-cell atlas using a material driver. The eye controls can use different states for a wink. Expressions.png demonstrates four combinations on Hermione. Previous face bones remain for compatibility with the student rig. Expression animation uses the custom properties.

Edit the source PNGs in textures/ with Krita. The eye and mouth atlases each contain four 256 × 256 frames horizontally. Preserve RGBA alpha and dimensions. After editing, replace the corresponding image in Blender and pack again, or rebuild. Hair card images use the full vertical texture from root to tip.

## Regenerate

Run `python rebuild.py` here. It reads the selected child GLB and Blender Studio ZIP, copies the textures, builds in a temporary review directory, reopens and verifies the file. Obtain the sources using `python download_assets.py` at the repository root.

For a standalone copy, run `python rebuild.py --base "path/to/girl.glb" --hands "path/to/human_base_meshes_v1.4.1.zip"`. The extracted human_base_meshes_bundle.blend also works for --hands. Set --blender if necessary. Use Blender 5.3 and Python 3.9 or newer.

cast.json retains the roster, colors, proportions and uniforms. build.py contains the costume geometry, skin weights, face sheet UVs and hair card curves. make_textures.py generates the initial PNGs with Pillow. To regenerate the atlases safely, copy it and cast.json to a fresh folder, run `python make_textures.py`, and compare the output before replacing edited textures.

## Modeling references and source

- [Hair Cards_FBX by POLYTRICITY](https://sketchfab.com/3d-models/hair-cards-fbx-ad1ac6f162ff43a3ae175982bf770c3e) — downloadable CC Attribution 3D reference for alpha hair cards.
- [Hair Factory v1.0](https://blendswap.com/blend/5913) — CC0 Blender reference for RGBA hair textures on mesh surfaces.
- [Short hair card](https://www.blendkit.com/asset-gallery-detail/4793aff4-5e46-4902-a329-314731ebde09/) — reference for layered short hairstyles.
- [Animating Faces with a 2D Texture in Blender](https://www.youtube.com/watch?v=E96m9Z4iTcc) — separate eye and mouth UV animation technique.

These references inform the technique. The student hair cards and RGBA atlases are newly generated editable project assets.

The common body and face source is [Mint Girl Base Body Mesh](https://mint.gg/free-3d-models/girl-base-body-mesh), CC0, with 9,928 welded vertices and 19,852 triangular faces. The shared hands reuse Blender Studio [Human Base Meshes v1.4.1](https://www.blender.org/download/demo-files/), CC0. Both source files are registered in download_manifest.json. No Astra pass has been applied.

verify.py verifies the source checksum, shared geometry, open garment boundaries, independent texture drivers and alpha hair materials, linked garment edits and independent poses. Advanced retopology, articulated fingers, full expression libraries and motion tests remain future work.
