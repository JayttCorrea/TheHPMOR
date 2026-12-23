# Chapter 78 • Pilot asset plan | REV0

**Goal** — Tell the whole battle, at the length it needs, with one student rig, one woodland set and a small library of actions and props that can serve later episodes. This is a proposed build list. Counts are starting budgets pending the animatic. No production assets are approved by this document.

**Start here** — Read PLAN.md, resources/3d-models.md and assets/environments/grounds/README.md in the repository. The existing Grounds.blend is a layout reference. The eight downloads are verified starting files. They still need art direction, rigging or cleanup before use in shots.

## What the audience must see

| Beat | What to show | Packages | One-off work to keep in the shot |
| --- | --- | --- | --- |
| Three armies | Three leaders signal to matching squads. Read each side by shape and emblem even in shade. | Stage, Students, Uniform, Woods, Motion, Titles | Opening formation and sightlines |
| Pursuit | Neville and Goyle ride identical brooms. A hit turns Neville’s broom red. Teammates break formation to slow his fall. | Students, Uniform, Woods, Flight, Magic, Motion | Chase curves, hit timing, group rescue and landing |
| Ambush | The same tree used as cover hides a second attacker. A runner ducks a volley while allies cast. | Woods, Motion, Magic, Wand | Blocking, casts and reactions timed to the cut |
| Duel | Draco blocks on his glove. Hermione disarms him with a kick. Show the loose wand and his reach for it. | Students, Uniform, Wand, Motion, Magic | Foot-to-wand contact, release frame and landing |
| Stored sunlight | Seed the acorn collection and green lenses early. Reveal the covered cauldron, airborne liquid, violet glare and visibility through green lenses. | Brew, Eyewear, Light, Woods, Motion | Hand timing, liquid arc and matched before/after views |
| Reversal and invitation | Dragon anticipates the flash. Show goggles and captured glasses changing hands. Padma leads Dragon to victory despite Draco’s personal defeat. End with a contributor invitation. | Eyewear, Students, Uniform, Light, Titles, Score | Reaction poses, final grouping and invitation copy |

The action overlaps. Intercut preparation, duel and pursuit. Avoid implying that one flash wins the entire battle for Chaos. The chapter uses separate engagements. If showing both releases, vary the view, participants and outcome with the same effect. Source cues are in the local HPMOR PDF, file pages 1250–55, 1263–64 and 1270–76.

## Build order

1. **Layout first.** Use Grounds.blend and simple stand-ins for the full animatic. Mark the nearest camera distance for each visible asset. Decide whether Dean and Padma need close-ups, how much liquid is visible and which trees get touched. This sets the polishing budget.
2. **Prove reuse in 60–90 seconds.** Assemble one clearing, two students, one uniform with three presets, a wand, two instances of the same broom and one spell. Reuse those students for a ground exchange. Add a short lens/flash insert with a placeholder vessel. A second contributor should be able to swap a uniform, redirect a flight and render without rebuilding any rig.
3. **Complete the pilot.** Fit the five lead looks, supporting variants, final potion props and remaining actions to the approved shots. Finish the score, title cards, six subtitle files and credits. Promote detail only where visible.
4. **Defer** castle interiors, detailed village, stadium spectators, full school population, individual crowd rigs, full forest simulation and elaborate liquid simulation. Reopen an item only if a retained shot needs it.

## Contributor work packages

Each bold name is a task someone can claim. The dependencies describe what must be stable before the task is finished. Rough work can start with stand-ins.

| Package | Minimum reusable deliverable | Depends on | Ready when |
| --- | --- | --- | --- |
| **Stage** | One shot template in metres with wide, tracking and insert camera setups, overcast light, color settings, subtitle guides and preview render | Grounds layout | Two shots link the same set and cut together without a scale or exposure jump |
| **Students** | One age-appropriate student base for both boys and girls, using the selected smaller-headed girl.glb as the shape reference, shared skeleton and facial controls. Fit five lead looks for Harry, Hermione, Draco, Neville and Goyle. Start with six mix-and-match background looks. Reserve two for Dean and Padma if featured. | Agreed proportions and style | A short and a broad student play the same cast and riding actions with hands aligned. Faces read curiosity, strain, surprise and relief without speech |
| **Uniform** | One camouflage outfit with separable shirt, trousers, boots, pocket and glove. Three emblem and trim presets for Chaos, Dragon and Sunshine. One detachable shield glove for Dragon. | Students | Swap allegiance without editing the body. Recognize all three in a small grayscale frame. Check knees and elbows in crouch and flight |
| **Wand** | One adjustable wand with grip, tip and release controls. Vary length, handle and finish | Student hand controls | Change hands, aim the effect and drop the wand without a position jump |
| **Woods** | One linked woodland kit. Start with three tree forms including oak, two shrub clusters, one fallen trunk, two rock shapes, a path, leaf litter and ground materials. Add one wind control and a fixed scatter seed | Stage | Dress A, B and C from the same pieces. Preserve cover between reverse angles and keep the flight corridor clear |
| **Motion** | Reusable Blender Actions for idle, signal, run, crouch, aim, cast, block, dodge, hit, fall and recovery. Add hand poses for grip, scoop and glasses. Layer gaze and expression separately | Students, Wand | Offset squad timing and reuse a cast while stationary and moving without sliding feet or losing the grip |
| **Flight** | One broom rig with seat, hand targets, bank, pitch, steering and red hit state. Rider actions for lean, dodge, look back, release and fall | Students, Woods | Two riders follow independent editable curves. A rider can detach while the broom continues |
| **Magic** | One effect with start, target, travel time, color, width and impact controls. Presets for Sleep Hex, red stunbolt, glove impact and Hover Charm. Keep the lift on the character rig | Wand, Motion | Change attack timing without reanimating the caster. The glove visibly stops a bolt and the rescue visibly slows the fall |
| **Eyewear** | One green lens shader and two frames, Chaos sunglasses and Dragon potion goggles. Adjustable head fit and hand attachment. Include Harry’s regular glasses in the face fitting | Students, Uniform | Show pocket to hand to face, then transfer a pair to another student. Distinguish the two frames in silhouette |
| **Brew** | One editable cauldron with separate liquid surface, covering cloth, water, one acorn with detachable cap and an oak leaf. Instance handfuls. Pose the uniform shirt as a collection bag if visible | Uniform, Woods | Reuse the acorn on the forest floor, in hand and in the vessel. Cloth lifts and vessel tips without baked-in light |
| **Light** | One animated spill shape, violet emission, local illumination, glare and green-filtered viewpoint. Independent strength and duration controls | Stage, Brew, Eyewear | Compare the same framing with and without lenses. Keep the action and captions legible. Use a sustained bloom with a controlled fade |
| **Titles** | Editable opening identifiers, three emblem vectors shared with Uniform, invitation, credit roll, glossary, timing sheet and six UTF-8 subtitle tracks | Animatic for timing, final credits register | One picture master supports en, zh-Hans, hi, es, ar and pt-BR. Check Arabic direction, Hindi shaping, Chinese glyphs, line breaks and safe margins |
| **Score** | One original instrumental theme with three army variations, pursuit rhythm, reveal and ending. Keep editable MIDI or MusicXML, instrument list, stems and mix. A documented public-domain composition and recording are also acceptable | Animatic cue markers | Retime the reveal independently. Music only, with no voices, narration or sound effects |

## Use what we have

Run `python download_assets.py --check` at the repository root to inspect dependencies. Use `python download_assets.py` for missing files. Keep unmodified downloads in ignored external/ storage. Record the manifest entry and license when publishing a derivative.

| Existing input | First use | Avoid duplicating |
| --- | --- | --- |
| Selected child source (girl.glb), MPFB, Blender Studio Human Base Meshes and MakeHuman neutral OBJ | Use the smaller-headed Mint mesh as the common child shape reference. Evaluate MPFB or retopology to obtain clean deformable geometry. The existing student lineup is the design reference. | Maintain one child topology, shared rig and control vocabulary for both boys and girls |
| Witch broom and KayKit wooden wand | Correct scale, separate grips and add attachment points | Keep one source for all riders and casters |
| Cauldron and acorns with oak leaves | Adjust the oversized acorn to hand scale. Give the vessel a plain grey exterior and removable contents | Reuse in future Potions lessons and woodland scenes |
| Temperate forest starter and granite boulder | Extract useful pieces, simplify distant forms and reserve close-up work for contact surfaces | Keep the generated canopy for distant views. Exclude its stand-ins inside dressed areas |
| Grounds.blend | A duel (570, 295), B preparation (810, 435), C chase (850, 105), in Blender XY metres. All are provisional | Keep one world layout. Link a detailed patch per camera area and preserve the landmark positions |

## How to share a change

- **Library** — Publish a named collection per reusable asset in assets/ under its existing category. Keep the master mesh, rig, material controls and common actions there. Use relative paths. Retain original editable sources and disclose any Astra refinement, settings and input provenance.
- **Variant** — Change hair, proportions, clothing, insignia or material settings through named controls. Give each lead an individual silhouette and performance. Keep bone names and attachment points stable. Use simpler geometry for distant students.
- **Shot** — Link a pinned library version and use overrides for performance. Keep camera paths, crowd spacing, timing and unique interactions local. Share the wand release control. Keep Hermione’s exact kick choreography in the duel shot.
- **Delivery** — Include a preview, dependencies, author, license, source links, scale, controls and a short edit-and-render example. Preserve the source beside any generated result. Keep caches local. Test one change in two shots before publishing an update. Record the shots affected by changes to controls.
- **First volunteer tasks** — Illustrators can draft three monochrome emblems. Environment artists can prepare the oak and litter from one leaf asset. Prop artists can fit the two eyewear frames to a shared head. Animators can block the glove deflection and release on stand-ins. Translators can start the army and spell glossary before dialogue timing is locked.

## Textured student production approach

Use single-layer fitted garment surfaces, with open hems and no thickness modifiers. Use UV-mapped facial sheets with independent keyframeable eye and mouth atlases. Hair uses reusable strand-alpha textures on thin curved cards. Preserve mesh, rig and animation controls across characters. See [the student asset guide](../assets/characters/students/README.md) for editing instructions and reference models.
