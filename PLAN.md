# HPMOR — AI-assisted animated film project

**Production plan · REV0 · 20 December 2026**

## 1. Project objective

Create a community-produced animated adaptation of *Harry Potter and the Methods of Rationality* (HPMOR), by Eliezer Yudkowsky, using reusable 3D characters, environments and animation in Blender. ChatGPT/Codex will be the project's AI collaborator for writing, visual development, animation preparation, original music composition and repetitive technical work. Blender will generate the final visual frames from editable 3D scenes.

Build a production system that independent contributors can install, understand, extend and use to submit assets and shots. The open-source code and legally shareable production assets should be useful even to people working on unrelated animated films.

### AI and pilot soundtrack decisions

- ChatGPT/Codex is the designated AI collaborator. It will be responsible for AI-assisted production tasks, directly creating or modifying human-editable project files and using Blender's normal tools and interfaces. Contributors use the same editable files and documented workflows.
- The first technical demonstration and pilot will have a music-only soundtrack. There will be no spoken dialogue, narration, vocal performances or sound effects during these first productions. Visual action, facial expressions, staging and occasional text cards can convey the story.
- The music will consist of demonstrably public-domain instrumental works and recordings, or original instrumental compositions created by ChatGPT/Codex for the project. For original pieces, preserve the editable score or MIDI, arrangement, instrument settings and rendered audio.
- Public-domain music must have documented status for both the musical composition and the particular recording. Original tracks should preserve the source files and any rights or license information for the sounds used to render them.
- The soundtrack and the effectiveness of visual storytelling will be assessed after the pilot. Any decision to introduce voices or additional audio in later productions will be made separately.

### Mandatory requirement — human-friendly editing and execution

All project files, assets, tools and generated production data must be organized for human use. A contributor must be able to understand, open, edit, execute and reuse the material using documented tools, even when it was originally created by AI. This is a project-wide acceptance requirement.

| Area | Required standard |
| --- | --- |
| Files and folders | Descriptive, consistent names, a predictable hierarchy and relative paths. A contributor can locate the source file, its dependencies and its associated documentation without searching through AI-generated output. |
| Scripts and production data | Readable source code, meaningful names, clear comments where helpful and editable settings in documented JSON, YAML or other appropriate open formats. Keep screenplay and production notes in standard editable document or text formats. |
| 3D models and scenes | Native editable Blender files with logically named objects, collections, bones, materials, modifiers and animation tracks. Preserve useful procedural controls, source meshes and editable animation. Provide organized rigs and previews. |
| Textures and concept art | Supply suitable editable source files, including layers where applicable, along with any flattened images used by Blender. Preserve editable material node networks. |
| Animation and VFX | Edit body motion, expressions, cameras, lights and effects through normal Blender controls. Retain keyframes, rig controls and procedural effect settings when publishing approved shots and baked caches. |
| Audio and editorial | Provide individually named music files, original editable MIDI or notation where available, instrument assignments, separate audio stems, editable timelines and text-card source files alongside finished media. Apply the same source-file standard to any audio added in later productions. |
| AI workflows | Supply readable prompts, structured instructions, workflow files, settings, model references and intermediate source assets when relevant and shareable. AI-generated content must enter the ordinary human-editable production workflow. |
| Execution | Document installation, dependencies, tool versions, inputs, outputs and expected results. Provide simple commands or Blender interface actions for common tasks such as opening a sample scene, running a tool, generating a preview and rendering a shot. |
| Portability | Use project-relative dependencies, declared external asset references and suitable open or widely supported file formats. Common project operations should work from a fresh documented installation. |

Human edits to AI-generated files are authoritative once approved. Regeneration must retain approved edits or present a reviewable comparison before replacing them. Provide controls for regenerating an individual asset, scene or shot while preserving the rest of the approved production. Each project tool needs a clear entry point, meaningful status and error messages, and an example a first-time contributor can follow.

### Starting material

| Item | Recorded value |
| --- | --- |
| Project directory | `C:\Users\Public\Harry Potter and The Methods of Rationality` |
| Existing material | `hpmor.pdf` (5,866,324 bytes) |
| PDF length | 1,983 pages |
| Extracted word count | Approximately 638,499, including supplementary material and extraction artifacts |
| Story scope | 122 numbered chapters in the original online publication |
| Existing production assets | None found in the directory |

The PDF is the project's local reading reference. Its outline and the official online chapter numbering provide starting points for a chapter index. [HPMOR chapter directory](https://hpmor.com/) · [Final chapter](https://hpmor.com/chapter/122)

## 2. Format and creative direction

**Recommended format is an episodic animated series, with the option to combine completed story arcs into feature-length movies.** Each episode should contain complete dramatic beats and reuse the same characters, sets and technical pipeline. Individual shots and sequences should remain independently editable and renderable.

At an illustrative reading speed of 150 words per minute, the local text represents about 71 hours of narration. The screenplay will need to condense exposition, preserve important arguments and convey information through action, expressions, diagrams, experiments and occasional text cards. During the music-only demonstration and pilot, develop the visual language of the adaptation and determine how effectively the story can be conveyed without spoken lines.

| Format | Approximate finished running time | Role |
| --- | ---: | --- |
| Proof of concept | 60–90 seconds | Test a full production workflow with a very small cast |
| Pilot | 3–5 minutes | Demonstrate the storytelling, performance and visual quality |
| First complete episode | 10–15 minutes | Establish whether a volunteer team can repeat the process |
| Regular episodes | 20–30 minutes | Develop the larger story in manageable releases |
| Compiled movies | 80–120 minutes each | Combine and refine completed arcs when appropriate |

The total episode and movie count remains a screenplay decision. Create an index of the complete story, divide it into narrative arcs and map those arcs into episodes before committing to a total runtime. As an example of scale, 30 half-hour episodes would contain 15 hours of animation.

### Proposed visual approach

- Stylized cinematic 3D animation with expressive faces, readable silhouettes, detailed materials and atmospheric backgrounds. Establish a distinct visual identity from the novel's descriptions and original concept art.
- Use a consistent character design sheet, costume guide, lighting guide, color palettes and environment layout for the entire production.
- Maintain three levels of detail for important characters and environments where measured performance justifies it. Background characters can share simplified meshes, rigs and clothing variations.
- Design character interactions with strong eye contact, body language and staging. Use motion graphics, text cards or visual experiments selectively to make reasoning understandable on screen.
- Employ dynamic staging for magic and action while keeping effects modular and reusable.

## 3. Project rights and open-source structure

HPMOR is an adaptation of the Harry Potter setting. Its author encourages further writing in his version of the universe at the end of chapter 122. That statement supports fan writing, while the proposed audiovisual adaptation and open redistribution require a clear scope of permission. Brazilian copyright law, including Article 29 of Law 9,610, covers adaptation and audiovisual use. The US Copyright Office also identifies film versions of novels as derivative works. [Author's statement](https://hpmor.com/chapter/122) · [Brazilian copyright law](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm) · [US Copyright Office Circular 14](https://www.copyright.gov/circs/circ14.pdf)

Before publishing adaptation-specific production material or finished episodes, obtain written clarification from Yudkowsky and identify the necessary permissions for the underlying Harry Potter rights, including the intended distribution and contributor licenses. Confirm the scope of any permitted noncommercial production, public exhibition, derivative assets and future reuse.

The following structure allows work on reusable tools to begin while the adaptation permissions are resolved.

| Component | Proposed licensing arrangement |
| --- | --- |
| Independent pipeline utilities, schemas and documentation | MIT for independent software, CC BY 4.0 for original documentation |
| Blender API add-ons | GPL-compatible license, proposed GPL-3.0-or-later where appropriate |
| Independently created generic 3D assets, rigs, shaders and sound | CC0 or CC BY 4.0, with contributor consent |
| HPMOR text, adapted scripts, named characters, story-specific 3D assets and finished episodes | Release according to documented rights and permissions |
| Third-party assets, AI model weights, voice performances and music | Original license and agreed terms, recorded per asset |

Blender's GPL applies to its software. Artists retain their rights in created .blend files and renders, subject to the rights of content incorporated in them. Blender's FAQ also explains the GPL requirements for scripts using its Python API. [Blender license](https://www.blender.org/about/license/) · [Blender FAQ](https://www.blender.org/support/faq/)

Maintain a rights register containing each asset's author, original URL, license, redistribution permission, version and any attribution. Original concept designs should avoid actor likenesses and recognizable movie-production assets unless their use is specifically authorized. Obtain consent and redistribution terms for any real person's recorded or synthetic voice. Source audio, score, character models and artwork should have documented provenance.

## 4. Software stack

### Required for the initial project

| Software | Purpose |
| --- | --- |
| [Blender 5.2 LTS](https://www.blender.org/download/lts/) | Modeling, rigging, animation, layout, lighting, simulations, rendering, compositing and initial video editing |
| Blender Asset Browser and linked libraries | Reusable characters, environments, materials, actions and props |
| Blender Rigify | Common starting point for character body rigs, extended with face controls and shape keys |
| [Git](https://git-scm.com/) and [Git LFS](https://git-lfs.com/) | Scripts, text files, production metadata and versioned binary production files |
| [GitHub](https://github.com/) or self-hosted [Forgejo](https://forgejo.org/) | Public code repository, task board, documentation, contribution review and release history |
| [Krita](https://krita.org/) | Concept art, turnarounds, texture painting and storyboards |
| [Audacity](https://www.audacityteam.org/) | Edit music, clean audio and prepare the pilot soundtrack |
| Blender Video Sequencer and [FFmpeg](https://ffmpeg.org/) | First animatics, assembling image sequences, previews and final encoding |
| Blender Python API | Small project add-ons and automation for scene assembly, asset validation and rendering |

Pin the exact Blender LTS patch version and add-on versions in the repository after the proof-of-concept compatibility check. Blender's LTS page currently identifies 5.2 and 4.5 as supported branches. [Official LTS releases](https://www.blender.org/download/lts/)

### AI-assisted production with ChatGPT/Codex

ChatGPT/Codex will be the AI working with the project lead and contributors. Its tasks are performed through the available OpenAI capabilities, Blender, editable project files and conventional production software.

| Task | Method | Expected output |
| --- | --- | --- |
| Chapter analysis, script drafting and shot breakdown | ChatGPT/Codex analyzes the source and drafts editable production documents | Structured scene descriptions, script drafts and continuity checks |
| Concept and texture exploration | ChatGPT-assisted visual development, image generation where useful and artist refinement | Concept images, moodboards, material references and editable Blender materials |
| 3D asset creation | ChatGPT/Codex creates and runs Blender scripts, builds procedural geometry and helps artists refine meshes | Editable .blend assets, with reusable scripts and settings when applicable |
| Shot preparation | ChatGPT/Codex prepares scene records, camera placement, lighting, animation scripts and technical checks | Organized Blender shot files and visible preview renders |
| Body and facial performance | Blender keyframes and reusable actions, prepared with ChatGPT/Codex and reviewed by artists | Editable character animation, expressions and gestures |
| Original music | ChatGPT/Codex composes instrumental themes and arrangements, then produces an editable MIDI or MusicXML score for rendering using music software | Editable composition, instrument configuration, individual tracks and finished music |
| Text cards and timing | ChatGPT/Codex drafts and times occasional captions or intertitles | Editable text and timing records for the editor |
| Production maintenance | ChatGPT/Codex helps maintain the repository, pipeline scripts, documentation and task records | Reproducible tools, named files and contributor instructions |

Preserve the prompts, scripts, parameters and source assets needed to understand and revise any AI-assisted work. Common project operations should remain reproducible through the documented Blender and production tools when a contributor opens the files independently.

### Add as the contributor team expands

| Software or infrastructure | Purpose |
| --- | --- |
| [Blender Studio Pipeline](https://studio.blender.org/tools/pipeline/getting-started) | Adopt proven production conventions, linking and review workflows |
| [Kitsu](https://www.cg-wire.com/kitsu) and Blender Studio's Expo Manager | Shot and asset assignments, versions, review status and production reports |
| [Flamenco](https://flamenco.blender.org/usage/quickstart/) | Dispatch Blender frame jobs across available render computers with shared storage |
| [Kdenlive](https://kdenlive.org/) | Dedicated editorial and finishing if Blender's Video Sequencer becomes limiting |
| [Ardour](https://ardour.org/) | Multitrack music arrangements and final soundtrack mixing |
| [MuseScore Studio](https://musescore.org/) or [LMMS](https://lmms.io/) | Edit original scores or MIDI arrangements and render instrumental music using approved sounds |
| Object storage or project NAS | Large approved assets, caches, previews and final frame sequences |

Blender Studio describes an open production pipeline centered on Blender, with Kitsu and Expo Manager for tracking and production files. Use its workflow as a reference, introducing infrastructure when the number of contributors and jobs warrants it. [Blender Studio getting started](https://studio.blender.org/tools/pipeline/getting-started) · [Design principles](https://studio.blender.org/tools/pipeline-overview/design-principles)

## 5. Asset production plan

### Reusable assets for the full series

| Asset category | Required library |
| --- | --- |
| Lead characters | Harry, Hermione, Draco, Quirrell and Dumbledore, with original model sheets, rigged bodies, facial shapes, hair and costumes |
| Recurring characters | Professors, pupils, family members, antagonists and creatures, prioritized by the approved episode breakdown |
| Clothing | School robes, uniforms, casual clothes, adult wizard clothing, shoes and accessories |
| Environments | Home interiors, Hogwarts exterior, corridors, common areas, classrooms, Great Hall, library, grounds, train and other locations as required |
| Props | Wands, glasses, books, desks, letters, trunks, furniture, laboratory objects and magical artifacts |
| Animation | Walk, run, sit, stand, turn, talk gestures, gaze, reactions, wand motions and action moves |
| Facial performance | Brows, eyelids, smiles, frowns, squints, expressions and eye-direction controls. Mouth shapes for speech can be added later if required. |
| Magic and VFX | Spell particles, light trails, impacts, transformations, shields, smoke, magical glows and reusable effect emitters |
| Audio | Reusable instrumental themes, original editable music arrangements and rights-verified public-domain recordings. Additional audio assets depend on later soundtrack decisions. |
| Production templates | Cameras, lighting setups, scene naming, color management, render settings, compositor nodes and asset preview scenes |

### Asset sources and acquisition

- [Poly Haven](https://polyhaven.com/en/license) for CC0 materials, HDRIs and generic props.
- [ambientCG](https://ambientcg.com/) for surfaces and environmental materials. Record the applicable license for each import.
- Public-domain instrumental music with documented composition and recording status, and original project-created compositions with editable source files.
- Volunteer-created original meshes, costumes, textures, set designs, animation clips, music and effects for material central to the film.
- Blender Studio's publicly released assets where their specific license permits reuse. Study its rigs and production techniques.
- Optional commissioned assets should include the right to redistribute editable source files under the required terms.

### Character and environment standards

Each approved character should have a turnaround, neutral pose, dimensions, clean topology, UVs, materials, body rig, facial controls and expression tests. Keep the names and interfaces of rig controls stable so animation can be transferred between shots. Separate meshes and wardrobe pieces where practical.

Each set should have an agreed scale and origin, modular components, walkable floors, camera-friendly geometry, lighting presets and reusable materials. For medium and close shots, include enough detail to support the chosen art direction.

Deliver an editable `.blend`, a preview image, asset documentation, dependency list, license record and relevant tests. Include the source files and instructions needed to modify or regenerate each asset in accordance with the human-friendly editing and execution requirement. Link approved collections from asset files into shot scenes. The asset maintainer controls library updates while shot artists use appropriate library overrides and pinned asset versions.

## 6. Production pipeline

The production sequence below is repeated for each episode.

| Stage | Main activity | Deliverable |
| --- | --- | --- |
| 1. Source analysis | Extract chapter references, list story beats and track continuity | Chapter index and episode outline |
| 2. Adaptation | Develop a screenplay with the AI writer and human editing | Approved scene script |
| 3. Breakdown | Identify cast, sets, props, effects, visual beats, text cards and camera coverage | Scene and shot records with asset IDs |
| 4. Storyboard | Produce composition and action boards, with AI-assisted exploration | Storyboard and timed animatic |
| 5. Music | Select approved public-domain music or compose original tracks, synchronize the action with the musical timing | Approved music cues, WAV files and editable arrangement where applicable |
| 6. Layout | Link assets into shot files and establish blocking, camera and scene timing | Editable 3D shot and preview |
| 7. Animation | Build or apply reusable body actions, add facial expressions and refine visual acting | Animation-approved shot |
| 8. Effects and lighting | Apply shot-specific lighting, magic effects, simulation and materials | Lighting-approved shot |
| 9. Rendering | Render image sequences in Blender, with retries for missing frames | Approved frame sequence and render manifest |
| 10. Post-production | Composite, edit, synchronize and mix the music, grade and verify text cards | Episode master and distribution copies |

### How AI and Blender communicate

Create a machine-readable record for every scene and shot. ChatGPT/Codex proposes camera angles, character placements, emotion cues, musical timings, effects and required asset IDs in a validated JSON or YAML format. A small Blender add-on reads this data, links the approved assets, inserts rough cameras and character placements, imports approved music cues as needed and prepares the scene for review. Artists adjust the actual Blender file and approve each stage.

The minimum shot record should include:

- Unique episode, sequence, scene and shot ID, plus original chapter reference.
- Approved screenplay revision, scene duration, frame range and frame rate.
- Character and asset IDs with approved versions, musical cue IDs, character positions and action instructions.
- Camera and composition intent, animation requirements, lighting reference and VFX requirements.
- Assigned contributor, production status, review history, linked files and render settings.

Automate scene generation, animation preparation, render submission, preview generation and dependency checks first. Extend the toolset only when repeated work demonstrates a measurable benefit. Keep intermediate files so an artist can regenerate individual stages without discarding approved work.

### Technical production defaults

- 1920 × 1080, 24 fps, consistent AgX color management and a defined aspect ratio. Generate 720p previews while editing.
- EEVEE for layout and animatics. Choose EEVEE or Cycles for final production after a visual and render-time comparison using representative pilot shots.
- One editable Blender file per shot, using linked published asset collections and relative dependencies.
- Render numbered PNG images for simple shots, or half-float OpenEXR when lighting, compositing and extra render passes require them. Save final audio in 48 kHz WAV.
- Render by frame ranges to allow interrupted jobs to be resumed. Composite and encode from approved frames. Archive a high-quality master, subtitles (`.srt` or `.vtt`) and a web-friendly MP4.

## 7. Repository and contributor organization

Suggested working directory structure, to be created after agreement on rights and repository scope.

```text
project/
  README.md
  PLAN.md
  CONTRIBUTING.md
  LICENSES/
  docs/                  # style, workflow, story structure and setup
  pipeline/              # reusable utilities, Blender add-ons and schemas
  templates/             # shot, scene, asset and render templates
  assets/
    characters/
    environments/
    props/
    materials/
    animations/
    effects/
    audio/
  episodes/
    ep001/
      screenplay/
      storyboard/
      editorial/
      shots/
        sq010_sh010/
  manifests/             # dependency, license and release records
```

Source books, adaptation materials, unlicensed assets and private contributor recordings require controlled storage as appropriate. Use Git for project-created code, documents, manifests and source files. Publicly available external assets and references are registered in `download_manifest.json` with direct download links, local destinations, file sizes, SHA-256 checksums and source/license information. Run `python download_assets.py` to download and verify every listed file. The downloader preserves existing files and skips downloads already verified. Store these files in ignored local paths, with `external/` used for new external assets and `hpmor.pdf` retained at its existing location. Use Git LFS for original project-created binary source files that require version control. Store bulk render output, caches and large intermediate files outside Git. [Git LFS documentation](https://git-lfs.com/)

### Core roles

| Responsibility | Initial role |
| --- | --- |
| Direction and production | Project lead manages priority, creative decisions, volunteers and releases |
| Adaptation | Writer or editorial lead maintains the script and story continuity |
| Art direction | Lead artist approves a consistent style and designs |
| Asset creation | Modelers, texture artists, environment artists and riggers |
| Animation and layout | Shot artists, animation reviewer and camera direction |
| Music | ChatGPT/Codex as the original music composer, with human review, music editing and arrangement support |
| Pipeline and render | Technical maintainer manages reproducible Blender scenes, tools and jobs |
| Quality and releases | Editors and maintainers approve final shots, credits and releases |

A small starting team can combine roles. Aim for roughly 4–6 active contributors across direction, writing, Blender art, animation and technical work, with collaborators arriving for specific tasks.

### Contributor workflow

1. Install the pinned tools and open a sample scene. Follow `CONTRIBUTING.md` and the style guide.
2. Choose an available issue with clear deliverables, dependencies and acceptance criteria. Maintainers assign the work and register the asset or shot ID.
3. Work locally on the assigned file or branch. Reserve editing ownership for binary assets to avoid incompatible concurrent edits.
4. Submit a preview, the editable production source, dependency and license information, and a short description through the repository or production tracker.
5. A reviewer checks technical validity and visual quality. The contributor addresses comments, and the maintainer publishes an approved revision.
6. Credit contributors by asset and episode. Make role-specific onboarding tasks available, including simple props, documentation, sound cleanup, subtitles and shot previews.

Use a single public task board for shareable work. Maintainers approve submissions and creative changes. Keep meetings and written decisions accessible to distributed contributors. Provide a code of conduct and clearly identify how to report issues, request work and obtain review.

## 8. Production milestones

The dates below are proposed elapsed-time ranges for a small part-time core team. Recruiting, permission discussions and individual availability will affect them.

| Milestone | Estimate | Completion criteria |
| --- | --- | --- |
| M0 — Project foundation | Weeks 1–2 | Rights plan, repo structure, contributor guide, human-friendly file and execution standards, shot schema, initial software versions and project style proposal |
| M1 — Technical proof of concept | Weeks 3–5 | 60–90 seconds of Blender-rendered animation, two rigged characters, one set, visual acting, camera, one simple visual effect, music-only soundtrack and a reproducible project package |
| M2 — Pilot | Weeks 6–12 | 3–5 minute music-only edited sequence with approved designs, expressive character animation, lighting, timed text cards if needed and measured production throughput |
| M3 — First complete episode | Following 2–4 months | 10–15 minute coherent episode, reusable asset library, distributed contributor workflow and release-ready master, subject to permissions |
| M4 — Season production | After the first episode | Episode slate and schedule based on actual shot output, team capacity and rendering cost |
| M5 — Film compilation | After completed arcs | Assemble episodes into long-form edits if the story structure and distribution rights support them |

### Pilot scope

The opening chapter is a strong candidate for the eventual adapted pilot because its introductory character interaction and unusual event offer a contained location and an opportunity to test storytelling through visual performance and music. [Chapter 1](https://hpmor.com/chapter/1)

For the first technical proof, create a generic original scene in a study or living room with two characters, an object-based magical effect, expressive reactions and a music-only soundtrack. This tests the production system with independently shareable material. Reuse the pipeline for the HPMOR opening sequence when its permissions are established.

The pilot asset target is one room set, two or three fully rigged characters, one base clothing set per character, a reusable furniture pack, around 8–12 props, a gesture and reaction action library, a simple magical effect, an approved lighting setup and a music template. For a 3–5 minute pilot at an average 5–8 seconds per shot, roughly 23–60 shots will be needed. The approved animatic determines the actual count.

### First backlog

| Priority | Task | Deliverable |
| --- | --- | --- |
| 1 | Create project foundation and licensing register | Public-ready generic pipeline repository and written contribution rules |
| 2 | Index all source chapters and outline narrative arcs | Private working chapter and episode matrix |
| 3 | Establish Blender project template and version | Common lighting, color, frame and asset conventions |
| 4 | Prepare visual tests and approve style | Character sheets, room moodboard and render examples |
| 5 | Build first room, character rigs and props | Approved editable linked assets |
| 6 | Compose or source music and prepare expressive facial animation | Approved instrumental track, editable original music source and reusable face controls |
| 7 | Generate the first animatic and five representative shots | Working editorial sequence and measurable render timing |
| 8 | Finish technical demonstration | 60–90 second master and reproducible package |
| 9 | Prepare the adapted pilot when rights allow | Approved script, storyboard, shot list and production assignments |

## 9. Hardware, storage and production economics

### Starting hardware targets

| Workstation role | Practical starting target |
| --- | --- |
| Writing, editing metadata and review | Ordinary laptop or desktop, web browser and preview playback |
| Modeling and animation | 32 GB RAM, SSD, GPU with roughly 8–12 GB VRAM |
| Heavy asset work, local AI and rendering | 64 GB RAM, GPU with 16–24 GB VRAM if available, fast SSD |
| Shared production | Git-compatible hosting, large-file storage and fast local storage for active scenes |

These are planning targets. Use the hardware already available for M1 and adjust only where the representative scenes show memory or speed constraints. Individual artists can work with simplified scenes and proxy assets. Local or rented GPU workers can render the approved full-quality files when required.

### Rendering capacity example

A 20-minute episode at 24 fps contains 28,800 frames. Render time varies considerably with scene complexity, engine, quality settings and hardware.

| Assumed average per frame | One render worker | Four equivalent workers (ideal parallel time) |
| ---: | ---: | ---: |
| 15 seconds | 120 worker-hours | 30 hours |
| 60 seconds | 480 worker-hours | 120 hours |
| 180 seconds | 1,440 worker-hours | 360 hours |

At 480 GPU-hours and a hypothetical rental price of $0.50 per GPU-hour, compute would cost $240 for a single rendering pass, excluding storage, transfer and retries. This is an arithmetic scenario rather than an actual provider quote. If all frames average 5–20 MB, a single image sequence would occupy about 144–576 GB before compression differences or extra passes.

The M1 render comparison will determine whether EEVEE is sufficient for the intended style and whether Cycles' additional compute is justified. Measure wall time, VRAM, frame size and visible quality across close-up character performances, movement, detailed environments and magic effects. This measurement supports decisions about the final engine, resolution, hardware and cloud cost.

Track artist-hours separately from GPU-hours. Record the time spent on script, assets, layout, animation, lighting, revisions and editing for the completed demonstration. The resulting workload per finished minute, together with the approved asset reuse rate, should determine the schedule for the full production.

Budget categories are rights clearance where necessary, music production, paid assets where necessary, storage and bandwidth, and rendering. Begin with the required free software using existing computers. Decide paid spending from the results of the proof of concept.

## 10. Acceptance criteria for completed shots

Every shot should pass an editorial check against the approved screenplay and animatic, including story clarity, timing, performance, character appearance, continuity and sound. Technical review verifies the right asset versions, editable files, no missing links, frame range, frame rate, color settings and complete renders. Contributors must provide the corresponding rights and credit information for new assets.

For every new asset or tool, the reviewer must be able to identify the editable source, understand its organization, make a representative change and use or execute the result by following the supplied instructions. Apply the same standard to human-created and AI-generated submissions.

At the proof-of-concept milestone, a second contributor should be able to retrieve the sample project, open it in the pinned Blender version, follow the documentation, edit an assigned shot or asset and render the intended output using the documented workflow. This checks whether the workflow supports real participation before the community grows.

## 11. Initial decisions for the project lead

The first production decisions are the degree of visual stylization, episode duration, adaptation fidelity, intended public distribution and volunteer participation model. The first technical demonstration and pilot use music only, with original compositions from ChatGPT/Codex or verified public-domain instrumental works and recordings. Where text cards are used, English is proposed to match the source PDF, with editable text for later localization.

The immediate goal is to establish the generic production foundation and complete a short Blender-rendered demonstration. The adaptation-specific release plan depends on the rights obtained. All technical recommendations above are REV0 proposals for validation during the first milestones.


## 12. Local workstation setup — 20 December 2026

1. Inventoried the existing workstation software. Blender 5.3.0 was already installed, its background execution works, and Rigify is available. Git 2.55.0, Git LFS 3.7.1 and Audacity 3.7.9 were present. Start the technical proof with the installed Blender version and select the pinned production version after the compatibility check.
2. Verified the existing Artcraft suite. ArtCraft Launcher 0.21.0, PhotoCraft 0.24.1, CADCraft 0.21.0 and SolidCraft 0.56.0 are available. Use these tools when their editable output and workflow support the production requirements. Blender remains the main 3D and rendering tool.
3. Installed the missing free desktop software with Windows Package Manager and verified each package registration and executable location.

| Software | Installed version | Project purpose |
| --- | --- | --- |
| Krita | 5.3.5 | Concept art, storyboards and texture editing |
| FFmpeg | 9.1 | Video encoding, frame assembly and media processing. Command-line execution verified. |
| MuseScore Studio | 4.7.8 | Original instrumental composition and editable musical notation |
| LMMS | 1.2.2 | MIDI-based arrangements and synthesis |
| Kdenlive | 26.12.0 | Optional timeline editing and finishing |

4. Moved the REV0 plan to the project directory and verified its file integrity. It is the canonical project plan.
5. Desktop installation is complete. Production tracking servers, render-farm infrastructure and additional optional tools can be configured when the first demonstration requires them.
6. Connected the project directory to [TheHPMOR on GitHub](https://github.com/JayttCorrea/TheHPMOR), preserving the remote main branch history. The first project commit contains the plan, public contributor documentation, Git ignore rules and Git LFS configuration.
7. Added a public dependency manifest and a cross-platform Python downloader. Verified the archived 27 March 2015 HPMOR PDF matches the original local copy, downloaded it into a scratch directory to validate the link and checksum, and confirmed subsequent runs skip existing verified files.
