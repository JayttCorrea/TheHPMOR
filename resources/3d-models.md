# Free 3D assets and neutral base meshes

The following sources are starting points for Astra to refine in Blender. Preference is given to assets with documented licenses permitting modification and reuse. Use editable meshes, named objects, clean topology and a consistent scale when preparing any asset for production.

## Verified starter downloads

These files are registered in [download_manifest.json](../download_manifest.json). The project downloader retrieves the original public files into `external/` and verifies their exact sizes and SHA-256 checksums.

| Asset and source | License | Format and local path | Proposed pilot use |
| --- | --- | --- | --- |
| [Blender Studio Human Base Meshes v1.4.1](https://www.blender.org/download/demo-files/) | CC0 | ZIP with native Blender asset library, `external/characters/human_base_meshes_v1.4.1.zip` | Male and female realistic or stylized bodies, heads, hands, feet, eyes and primitive sculpting bases. Best initial source for editable hero and background characters. |
| [MakeHuman neutral base mesh](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj) | [CC0 core assets](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md) | OBJ, `external/characters/makehuman_base.obj` | Androgynous human geometry (19,158 vertices, 18,486 faces in the downloaded file). Use for experimental customized proportions and topology refinement. It is a base mesh, with no production rig supplied in this OBJ. |
| [Tevy Witch Broom v1](https://tevy.dev/models/witch-broom) | CC0 | GLB, `external/props/witch_broom_v1.glb` | Traditional twig broom, approximately 1.5 m long, to develop individual flying broomsticks. |
| [KayKit wooden wand — Kay Lousberg, via Kitpile](https://kitpile.com/en/assets/wand-41) | [CC0](https://kaylousberg.itch.io/kaykit-adventurers) | GLB, `external/props/kaykit_wooden_wand.glb` | Simple wooden wand with 150 triangles, a useful generic starting shape for distinct wand designs. |
| [Tevy Cauldron v1](https://tevy.dev/models/cauldron) | CC0 | GLB, `external/props/cauldron_v1.glb` | Iron vessel with editable potion geometry for Harry's sunlight-potion preparation. Replace the starting potion color and effects as required by the approved design. |
| [Acorns and oak leaves — 3DAssets.dev](https://3dassets.dev/assets/almanac-gardens-acorn-cluster-51cfdc1d) | CC0 | GLB, `external/props/acorns_and_oak_leaves_v1.glb` | Small prop set for the potion ingredients. Correct the source model's enlarged miniature scale before using it. Source reports AI-assisted creation. |
| [Dense Temperate Forest Flora — 3DAssets.dev](https://3dassets.dev/packs/dense-temperate-forest-flora) | CC0 | GLB starter scene, `external/environment/temperate_forest_starter_v1.glb` | Reusable low-poly woodland blockout with broadleaf and conifer species, ground plants, rocks and deadwood. Individual meshes are available through the source pack. Source reports AI-assisted creation. |
| [Tevy Half-Buried Granite Boulder v1](https://tevy.dev/models/half-buried-boulder) | CC0 | GLB, `external/environment/granite_boulder_v1.glb` | Mossy stone for forest paths, obstacles, set dressing and close-up refinement. |

The Blender bundle includes named realistic and stylized male and female body assets, generic and realistic primitive heads, and separate anatomical components. Extract the ZIP into `external/characters/` to use its native `.blend` and asset catalog in Blender. Add the extracted folder as an Asset Library if useful. It is also available through the Blender Downloads page cited above.

The core download set has been checked for file structure and model payloads. The GLB files are intended as source material to import into Blender and customize. The project's final designs, rig compatibility and scene performance still need creative and technical review.

## Additional free model candidates

These catalog links are useful source options. Certain creators distribute free subsets through their own download pages, so choose the free version and register the exact downloaded files and checksums before adding them to the automated manifest.

### Characters and clothing

| Resource | License / free availability | Useful assets |
| --- | --- | --- |
| [MakeHuman / MPFB](https://www.makehumancommunity.org/mpfb/index.html) · [Blender extension](https://extensions.blender.org/add-ons/mpfb/) | [CC0 core meshes, skins and targets](https://static.makehumancommunity.org/about/license.html), open-source generator | Parametric age, body shape and facial proportions. Useful for adapting the neutral bodies into school-age characters and creating a varied group of soldiers. |
| [Quaternius Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) · [free Standard download](https://quaternius.itch.io/universal-base-characters) | CC0 art, free Standard package with paid Source option | Rigged humanoids, including a kit with regular, teen and superhero male/female proportions. Confirm which variants the current free package contains. |
| [Quaternius Modular Character Outfits — Fantasy](https://quaternius.com/packs/modularcharacteroutfitsfantasy.html) | CC0 artwork, free subset and paid full Source | Interchangeable fantasy clothing parts that can inspire or provide starting geometry for robes, boots and uniforms. |
| [KayKit Adventurers](https://kaylousberg.itch.io/kaykit-adventurers) | CC0 artwork, free 2.0 download | Stylized rigged characters and accessories for distant crowd tests or provisional animation. |
| [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) · [Library 2](https://quaternius.com/packs/universalanimationlibrary2.html) | CC0 motion data, free subsets | Reusable locomotion, evasive motion and combat action references. Retarget and adapt the clips to the approved Blender rigs. |

### Architecture and environments

| Resource | License / free availability | Useful assets |
| --- | --- | --- |
| [Poly Haven Pine Forest](https://polyhaven.com/collections/pine_forest) | [CC0](https://polyhaven.com/en/license) | Realistic woodland models, materials and environmental references. Useful when improving the initial forest blockout. |
| [Poly Haven Fir Tree 01](https://polyhaven.com/a/fir_tree_01) | CC0 | Detailed procedural conifer variants for establishing shots and close-to-camera foliage. |
| [Quaternius Ultimate Nature Pack](https://quaternius.com/packs/ultimatenature.html) | CC0; free FBX, OBJ and Blend | 150 generic nature models. Useful for trees, ground foliage and background forest variations. |
| [Quaternius Medieval Village MegaKit](https://quaternius.com/packs/medievalvillagemegakit.html) | CC0 artwork; free subset and paid Source | Modular walls, floors, stairs, roofs, doors and windows, useful for starting independently designed castle structures and later Hogsmeade sets. |
| [Quaternius Modular Dungeons](https://quaternius.com/packs/modulardungeon.html) | CC0 | Reusable generic stone corridors and dungeon components for later Hogwarts interiors. |

### Props and materials

| Resource | License / free availability | Useful assets |
| --- | --- | --- |
| [Quaternius Fantasy Props MegaKit](https://quaternius.com/packs/fantasypropsmegakit.html) | CC0 artwork; free subset and paid full kit | Fantasy tools, bottles, potions, books, furniture and other later school set dressing. |
| [Poly Haven Wooden Broom](https://polyhaven.com/a/wooden_broom) | CC0 | Additional weathered wood and bristle reference for improving broom geometry and materials. |
| [Tevy Fallen Dead Branches v2](https://tevy.dev/models/dead-branches) | CC0 | Woodland deadwood and natural obstacles for the aerial chase. |
| [Poly Haven Forest Floor](https://polyhaven.com/a/forest_floor) · [Mud Forest](https://polyhaven.com/a/mud_forest) | CC0 | PBR materials for leaf litter, dirt and wet woodland ground. Select resolution appropriate to the shot. |
| [ambientCG](https://ambientcg.com/) | [CC0 assets](https://docs.ambientcg.com/license/) | Material library for stone, cloth, wood, metal and other surfaces. Record each chosen material's URL and resolution in the manifest. |

## Refinement workflow for Astra

1. Open the neutral Blender asset library or import the selected OBJ/GLB into a new editable Blender scene. Preserve the original downloaded file.
2. Specify the desired proportions and purpose for each asset, with the project character or prop design sheet when available. Start with neutral stylized and realistic male/female meshes and use an age-appropriate character design for the school students.
3. Adapt shapes, proportions, faces, hair and clothing. For props and architecture, improve geometry, silhouettes, material layers, scale and named components using the reference catalog.
4. Keep model geometry, materials, UVs, modifiers and rig controls editable. For humanoids, standardize the body and facial rig before generating character-specific animation.
5. Save the approved, project-created derivative as an organized `.blend` in the project's asset library and record its source asset, version, license and changes. Maintain a thumbnail or preview for review.

The first priorities for Chapter 78 are the three army commanders and uniform system, Neville and Goyle for the aerial pursuit, the broom, the wand, the forest chase environment and the potion ingredients and cauldron. Supporting character and crowd variations can follow the approved shot breakdown.

## Additional neutral human modeling references

Four original [Mint CC0](https://mint.gg/free-3d-models/collection/base-meshes-and-mannequins) GLBs were downloaded and verified by importing them in Blender 5.3. They are kept in `external/characters/base-models/`, with one file per model.

| File | Source | Triangles | Project selection |
| --- | --- | ---: | --- |
| man.glb | [Male T-pose](https://mint.gg/free-3d-models/male-base-mesh-t-pose) | 18,626 | Adult man reference |
| woman.glb | [Female T-pose](https://mint.gg/free-3d-models/female-base-mesh-t-pose) | 19,558 | Adult woman reference |
| boy.glb | [Boy base body mesh](https://mint.gg/free-3d-models/boy-base-body-mesh) | 18,726 | Rejected for oversized head |
| girl.glb | [Girl base body mesh](https://mint.gg/free-3d-models/girl-base-body-mesh) | 19,852 | Selected shared child reference for boys and girls |

The four faceless meshes are AI-generated, have independent triangle topology, and include basic clothing fused into the body surface. They are useful as neutral visual references. The director selected the smaller-headed source (girl.glb) as the common child base for students of both sexes. Preserve a single topology and rig in the production derivative, with adjustable proportions, individual faces, hair and clothing. The original file name is retained for provenance. Comparison.png is a locally rendered neutral preview with illustrative character heights; original GLBs preserve source scale.

For the shared animation and sculpting foundation, also download [MPFB v2.0.18](https://extensions.blender.org/add-ons/mpfb/), saved as `external/characters/base-models/mpfb-v2.0.18.zip`. The MPFB extension is GPL-3.0-or-later and its core base mesh and morph targets are CC0 ([license information](https://github.com/makehumancommunity/makehuman-static-website/blob/master/content/MPFB/FAQ/is_it_really_free.md)). It offers age, gender and body sliders with a common topology, so the three selected body categories can share a mesh structure if the MPFB topology fits the approved silhouettes. The archive contains the original mesh and targets. Installation and character generation are future steps.
