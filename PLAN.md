# HPMOR — AI-assisted animated film project

**Production plan · REV0 · 20 December 2026**

## 1. Project objective

Create a community-produced animated adaptation of *Harry Potter and the Methods of Rationality* (HPMOR), by Eliezer Yudkowsky, using reusable 3D characters, environments and animation in Blender. ChatGPT/Codex will be the project's AI collaborator for writing, visual development, animation preparation, original music composition and repetitive technical work. Blender will generate the final visual frames from editable 3D scenes.

Build a production system that independent contributors can install, understand, extend and use to submit assets and shots. The open-source code and legally shareable production assets should be useful even to people working on unrelated animated films.

### AI and pilot soundtrack decisions

- ChatGPT/Codex is the designated AI collaborator. It will be responsible for AI-assisted production tasks, directly creating or modifying human-editable project files and using Blender's normal tools and interfaces. Contributors use the same editable files and documented workflows.
- The first technical demonstration and pilot will have a music-only soundtrack. There will be no spoken dialogue, narration, vocal performances or sound effects during these first productions. Visual action, facial expressions, staging and translated dialogue subtitles convey the story.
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
| Audio and editorial | Provide individually named music files, original editable MIDI or notation where available, instrument assignments, separate audio stems, editable timelines, subtitle tracks and text-card source files alongside finished media. Apply the same source-file standard to any audio added in later productions. |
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
| Pilot | As long as it needs | Demonstrate storytelling, tactical combat and visual quality in the selected Chapter 78 battle |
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
| Subtitles and text cards | ChatGPT/Codex drafts, times and translates English dialogue subtitles into the required languages | Editable UTF-8 subtitle files and timing records for the editor |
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
| 10. Post-production | Composite, edit, synchronize and mix the music, grade and verify multilingual subtitle tracks | Episode master and distribution copies |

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
| M1 — Technical proof of concept | Weeks 3–5 | 60–90 seconds of Blender-rendered animation testing the selected battle production strategies, with editable characters, a forest set, flight or combat action, a visual effect, music and a reproducible project package |
| M2 — Pilot | Weeks 6–12 | Chapter 78 battle at the length it needs, with original or public-domain instrumental music, expressive animation, magical combat, subtitles in six languages and measured production throughput |
| M3 — First complete episode | Following 2–4 months | 10–15 minute coherent episode, reusable asset library, distributed contributor workflow and release-ready master, subject to permissions |
| M4 — Season production | After the first episode | Episode slate and schedule based on actual shot output, team capacity and rendering cost |
| M5 — Film compilation | After completed arcs | Assemble episodes into long-form edits if the story structure and distribution rights support them |

### Pilot scope — Chapter 78, Taboo Tradeoffs Prelude: Cheating

**Selected by the project lead on 20 December 2026.** The recruitment pilot will adapt the magical training battle between Harry's Chaos Legion, Draco's Dragon Army and Hermione's Sunshine Regiment in Chapter 78. Its purpose is to attract contributors by demonstrating cinematic animation, magical action, humor and the distinctive scientific reasoning of HPMOR. [Chapter 78](https://hpmor.com/chapter/78)

The pilot has no time limit: it is as long as the story needs (project lead, 22 December 2026). A condensed screenplay and animatic will determine exactly which moments will be included. The first phase is strategy development and planning, followed by technical validation and production after the project lead agrees to proceed.

#### Proposed sequence

| Sequence | Content |
| --- | --- |
| Introduction | Establish the three competing armies, the commanders and the rules of the training battle. |
| Aerial combat | Neville and Goyle's broomstick chase through the forest. |
| Ground combat | Magical attacks, defenses, ambushes and tactical maneuvers. |
| Duel | Hermione against Draco. |
| Scientific trick | Harry prepares and releases the potion containing stored sunlight. |
| Conclusion | Show the battle's outcome and invite viewers to contribute to TheHPMOR. |

The tone should combine comedy, intelligent combat and cinematic spectacle. Maintain the strategic cause-and-effect relationships from the chapter when condensing the action into a short film. Avoid unnecessary exposition by using visual staging and concise dialogue subtitles.

#### Strategies to develop before production

| Challenge | Proposed strategy |
| --- | --- |
| Numerous characters | Develop a consistent reusable body and facial rig, interchangeable faces and hairstyles, modular clothing, recognizable hero silhouettes and simplified background soldiers. Determine the final cast from the approved shot list. |
| Three competing armies | Establish distinctive, consistent uniform accents and insignia so viewers can recognize the Chaos Legion, Dragon Army and Sunshine Regiment at a glance. |
| Forest environment | Build a single modular forest with reusable paths, trees, vegetation, open combat areas and sky lighting. Use linked environment collections across shots. |
| Aerial combat | Design editable broomstick rigs, reusable takeoff, banking, chase, dodging and landing actions, and controllable flight paths. Plan camera movement and silhouettes to keep the chase readable. |
| Magical combat | Establish reusable casting animations, spell effects, shields, impacts, reactions and tactical group movements. Keep the character actions and effects separately editable in Blender. |
| Scientific moment | Plan the preparation and release of the stored-sunlight potion through understandable close-ups and visual cause and effect. Design a reusable lighting and particle effect. |
| Camera and editorial | Develop the complete sequence as a low-resolution animatic before detailed animation. Use dynamic camera movements and clear action staging, with enough viewing time to read subtitles. |
| Rendering | Use Blender for final rendering. Choose the final engine, lighting complexity and crowd detail after representative battle shots can be evaluated for quality and rendering cost. |

The storyboard has 46 pictures. The animatic will fix the actual shot count. Start technical validation with a small representative subset of the forest, flight, character combat and magical-effect workflow before committing to the complete sequence.

#### Music and multilingual subtitles

The pilot will use original instrumental music composed by ChatGPT/Codex or verified public-domain instrumental recordings. Dialogue will be conveyed through timed subtitles. Character acting, gestures, camera staging and the musical soundtrack carry the visual storytelling and emotional rhythm.

The required minimum is the five most spoken languages by total first- and second-language speakers, plus Brazilian Portuguese. Use English as the master dialogue and subtitle track. [2026 language ranking](https://www.visualcapitalist.com/ranked-the-worlds-most-spoken-languages-in-2026/)

| Language | Subtitle code |
| --- | --- |
| English | `en` |
| Mandarin Chinese, Simplified Chinese writing | `zh-Hans` |
| Hindi | `hi` |
| Spanish | `es` |
| Modern Standard Arabic | `ar` |
| Brazilian Portuguese | `pt-BR` |

Keep each translation in its own human-editable UTF-8 `.srt` or `.vtt` file with synchronized timing. Maintain a single master video and provide language-specific subtitle tracks for viewers to select. Use consistent names for spells, armies and characters and review readability, timing, text shaping and right-to-left Arabic layout. Volunteers can review and improve the translated tracks independently of the 3D production.

#### Planning stages

1. Study Chapter 78 and select the battle moments to include.
2. Develop and approve the visual style of the characters, armies, forest and effects.
3. Elaborate strategies for character performance, group combat, flight and magical effects, including their human-editable production workflow.
4. Define the required assets, dependencies and reusable animation system.
5. Plan the screenplay, storyboard, animatic, music and all six subtitle tracks.
6. Estimate the production workload, required hardware and render cost from the agreed scope.

The project is at the strategy-development stage for this pilot. Approve the strategy and scope before beginning asset production or animation.

### First backlog

| Priority | Task | Deliverable |
| --- | --- | --- |
| 1 | Create project foundation and licensing register | Public-ready generic pipeline repository and written contribution rules |
| 2 | Index all source chapters and outline narrative arcs | Private working chapter and episode matrix |
| 3 | Establish Blender project template and version | Common lighting, color, frame and asset conventions |
| 4 | Develop and approve pilot strategies and visual style | Character and army designs, forest moodboard, flight and VFX approach |
| 5 | Build first forest modules, character rigs, broomsticks and props after strategy approval | Approved editable linked assets |
| 6 | Compose or source music and prepare expressive facial animation | Approved instrumental track, editable original music source and reusable face controls |
| 7 | Generate the first animatic and five representative shots | Working editorial sequence and measurable render timing |
| 8 | Finish technical demonstration | 60–90 second master and reproducible package |
| 9 | Prepare the selected Chapter 78 pilot when rights allow | Approved script, storyboard, shot list, music, six subtitle tracks and production assignments |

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

The first production decisions are the degree of visual stylization, episode duration, adaptation fidelity, intended public distribution and volunteer participation model. The first technical demonstration and pilot use music only, with original compositions from ChatGPT/Codex or verified public-domain instrumental works and recordings. The selected Chapter 78 battle will have an English master subtitle track and editable translations in Simplified Chinese, Hindi, Spanish, Modern Standard Arabic and Brazilian Portuguese.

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
8. Selected the Chapter 78 training battle for the first recruitment pilot. Recorded the proposed scope, production strategy, instrumental soundtrack and six-language subtitle requirement. Strategy development is the next planned phase.
9. Created a [production resource catalog](resources/README.md). Collected alternative Hogwarts maps and verified free model sources, including neutral human bases, broomsticks, wand, cauldron, acorns, terrain and woodland. Registered eight selected external downloads with versioned URLs, sizes and SHA-256 hashes. The resources support Chapter 78 strategy development and future Astra refinement.
10. Downloaded and verified 29 Hogwarts map images, including two floor-plan collections, grounds maps and Rowling's original sketch. Preserved the original formats in ignored `external/maps/` storage and registered every image and source in the public download manifest. The project's chosen map scale and layout remain strategy-development decisions.
11. Exterior map REV0 in progress. Compared the local Rowling sketch and LukeGki grounds with the catalog. Use an entrance-up local grid in metres. West (Mize) and north (Lexicon) remain unresolved. Build only exterior massing and grounds, leaving the impossible interior independent. Next build and verify the map. No background jobs.
12. Illustrated layout staged in the Codex task workspace (work/grounds.py, draw.py and Grounds.svg). Inspected the preview, connected the station to the landing and checked 400 samples of the boat route against the lake. Next verify the matching Blender terrain and install the set. No running jobs.
13. Built and verified the [REV0 exterior map](assets/environments/grounds/README.md). Reopened the Blender 5.3 file with 138 objects across seven collections and rendered the atlas and lake views. Installed and hash-checked the editable SVG, Blender scene, three source scripts and guide. Keep the future non-Euclidean interior independent of the shell. Next review proposed scale and forest staging. No running jobs.
14. Pilot asset planning in progress. Verified the grounds layout, eight starter files and Chapter 78 equipment and outcome (local PDF pages 1250–1276). Next document reusable packages, dependencies and shot-specific work. No jobs running.
15. Added the [Chapter 78 pilot asset plan](resources/pilot-assets.md) at REV0. Matched all 13 reusable work packages to six story beats and documented starter assets, dependencies, volunteer tasks and acceptance checks. Next use the animatic to confirm close-ups and cast before detailed production. Planning only. No running jobs.
16. Started student assets from the approved request. Checked Blender Studio v1.4.1 stylized body topology, eye offsets and proportions in Blender 5.3. Next build five linked variants and verify edit propagation and independent posing. No running jobs.
17. First lineup rendered from a shared 12,502-vertex base and one armature datablock. Identified shoulder trim clipping and limited facial differentiation. Next refine the kit and test independence and reuse before installing. Staging in work/students. No running jobs.
18. Installed the [student library](assets/characters/students/README.md) at REV0 for Neville, Harry, Hermione, Draco and Goyle. Reopened and rendered in Blender 5.3. Rebuilt from the registered ZIP and verified shared coat edits, independent forearm posing and modifier targets. Five students share 48 meshes and one 24-bone skeleton. Seven files hash-checked. Next review provisional looks and develop hand, face and contact controls. No running jobs.
19. Character model review: the user approved the design direction and requested different modeling bases. Downloaded four CC0 mannequin GLBs (adult man, adult woman, boy, girl), imported all four in Blender 5.3 and recorded their sources, checksums and limitations. Downloaded the official MPFB v2.0.18 archive for compatible age and body morphs. The existing student library is a design prototype pending a model selection. See resources/3d-models.md.
20. Character base selection: use the smaller-headed girl.glb source as one shared child model for boys and girls. The larger-headed boy.glb is rejected for production. Adult male and female references remain available. Updated the pilot asset plan and model catalog.
21. Rebuilt the five pilot students with the selected child mesh and preserved their costume, colors, hairstyles, relative heights and cast settings. Fitted the shared garments and rig to the new proportions, sculpted facial landmarks, added editable facial parts, and reused the detailed hand geometry from the original CC0 library. Rebuilt from both registered downloads, rendered the lineup and verified the 9,928-vertex common child source, 54 shared meshes, common 24-bone skeleton, linked edits and independent poses. Retopology and advanced animation controls remain future work.
22. Simplified all five student assets to single-surface fitted clothes, separate animated eye and mouth RGBA textures, and transparent scalp and hair cards. Preserved the child source and shared 24-bone skeleton. The five students share 36 mesh datablocks. Verified open garment edges, no Solidify, separate eye and mouth texture offsets, alpha hair materials, linked garment edits and independent arm poses. The packed Blender scene, nine editable PNGs, expression previews and referenced example models are in assets/characters/students/.
23. Child Base v3 cage (21 December 2026, Claude). Child Base v2 (Codex workspace, work/color) mixed a grid with raw triangles. Rebuilt it as one closed, symmetric, all-quad cage of 1,436 faces with loops at the eyes, mouth, shoulders, elbows, wrists, hips, knees and ankles, fitted to the v2 shape. Checked: no crossing faces, and shoulder, elbow, hip and knee bends with automatic weights. File, build script and preview are in assets/characters/child-base/. Next: user review, then refit clothing and rig. Students.blend still uses the old mesh. No running jobs.
24. Child Base v3 revised after user review (21 December 2026). The first v3 lost anatomy, mainly the thumb and palm, toes, ears, chin and shoulders. Retraced those from the v2 surface, added toes and a thumb that grows from the palm, and rebuilt the face loops from the project lead face reference (kept locally in private/references/face-topology, not for publication). Now 1,814 quads, no crossing faces, joint bends rechecked. Comparison.png shows v2, v3 and a difference map. The first v3 is in private/backups/2026-12-21. Next: user review, then refit clothing and rig. No running jobs.
25. Child Base v3 head redesigned after user review (21 December 2026): eyeballs as separate objects (Eye L, Eye R) under real lids, bowl-shaped ears, narrower jaw, windpipe and neck muscles. The body still follows v2; the head deliberately no longer does. Now 1,970 quads, no crossing faces, joint bends rechecked. Cartoon references are listed in private/references/face-topology/SOURCE.txt. The previous version is in private/backups/2026-12-21/child-base-v3-second. Next: user review, then refit clothing and rig. No running jobs.
26. Child Base v3 coloured with toon materials (21 December 2026): two-tone cel shading, ink outline (Solidify modifier), hand-placed shading in the 'Toon paint' attribute, placeholder T-shirt and shorts painted on the skin mesh. Mesh shape unchanged. Render with assets/characters/child-base/render_toon.py; result in Toon.png. Previous version in private/backups/2026-12-21/child-base-v3-third. Next: user review, then hair, eyebrows, clothing and rig. No running jobs.
27. Harry's Chapter 78 uniform (21 December 2026, Claude), in assets/characters/uniform: Uniform.blend is the Child Base v3 body wearing a camouflage shirt and trousers cut from the body cage and draped once with Blender's cloth simulation, plus collar, cuffs, pockets, belt, boots, Chaos Legion patch and red arm ribbon. Design follows the book (chapter 30: camouflage, small patch, optional ribbons), approved by the project lead; planned ribbons are red Chaos, yellow Sunshine, blue Dragon. Rebuild with build.py (about 45 seconds), render with render_toon.py, patch drawn by make_patch.py. Checked: no crossing cloth faces; no skin showing through in casting, crouching and riding poses with a temporary skeleton that is not saved. References in private/references/uniform/SOURCE.txt. Next: user review, then hair and eyebrows, the Sunshine and Dragon versions, glove and green glasses, permanent rig. No running jobs.
28. Chaos Legion patch replaced (21 December 2026) with an embroidered image the project lead generated in another AI tool from a prompt written by Claude; cropped to the circle in assets/characters/uniform/textures/Chaos patch.png and packed in Uniform.blend. Ink edges of the patch and pocket flaps cleaned up. make_patch.py removed. Previous version in private/backups/2026-12-21/uniform-first. Record the image tool and its licence terms before publishing. Next steps as in 27. No running jobs.
29. Chaos patch made more visible at the project lead's request (21 December 2026): diameter .072 to .104 (PATCH in build.py), cloth field recoloured from dark green to the ribbon red, gold and cream brightened. Same image otherwise; the green original is in private/backups/2026-12-21/uniform-green-patch. For the permanent rig: patch, pockets, buttons, belt and ribbon must copy the skin weights of the shirt or trousers directly under them (interpolated on the cloth surface, not taken from the body), otherwise the cloth cuts through them when he moves. No running jobs.
30. Chaos patch image source confirmed by the project lead (22 December 2026): generated with Google Gemini from a prompt written by Claude, then cropped and recoloured. Check Gemini's terms for generated images before publishing the pilot; no licence is claimed for it yet. No running jobs.
31. Cleanup at the project lead's request (22 December 2026): the old model versions child-base-v3-first, -second, -third, uniform-first and uniform-green-patch named in steps 24 to 29 are no longer in private/backups, and child-base/Comparison.png and Preview.png were removed (still in Git at bfaa6e4). The original green patch image is kept in private/references/uniform/Chaos patch original green.png. No running jobs.
32. Shared base for the child characters (22 December 2026, Claude): assets/characters/child-base/Child Base.blend, built by rig.py from the dressed Child Base v3. 77 bones with stable names, clickable colour-coded controls, 39 sliders (expressions, fingers, height, build, looks, outfit), leg and arm drag or rotate modes, eyebrows added. The clothes follow the build slider. new_child.py makes a child from children.json; README.md is the animator guide. Checked: five test children linked into one scene and posed separately, cast, crouch and run poses, no cloth crossings at rest from slim to heavy, no broken drivers. The five samples are tests, not characters. Finished children are copies, so base changes do not reach them. Next: user review, then hair, glasses and Harry's settings. The student library from steps 16 to 22 is unchanged. No running jobs.
33. Face redesign from the project lead's guide lines and expression sheet (22 December 2026, Claude): ear tops and upper lids at 1/2 of the head, nose and ear bottoms at 3/4, mouth just above 7/8. New eye shape with a strong upper lash, larger irises, thinner brows, uncoloured lips with one ink mouth line. A pointed chin was tried and rejected by the project lead; the earlier rounded chin, jaw and neck are kept. New sliders: Lids slant, Happy eyes, Iris size (42 in all). Sixteen expressions with slider values in child-base/README.md. Uniform draped again on the new body. Checked: no surface crossings on the body or, at rest, the uniform from slim to heavy; poses and five test children. References are local only in private/references/face-proportions. Next: user review, then hair, glasses and Harry's settings. No running jobs.
34. Harry's appearance collected from both books (22 December 2026, Claude): assets/characters/harry/DESCRIPTION.md, with chapter references, items not to copy and open choices. Next: the project lead confirms the open choices, then Harry's hair, glasses, scar and settings. No running jobs.
35. Base child cycles (22 December 2026, Claude): idle, walk, run and broom flying (replaced in step 36) in assets/characters/child-base/Child Cycles.blend, videos in child-base/cycles. They belong to the shared base, not to Harry. Few key poses on the coloured controls with named markers; the README explains poses, speed, stride and use on another child. Broom: Tevy Witch Broom v1 (CC0) with flat toon colours and its own control. Checked: loops close exactly; feet slide at most .7 mm (walk) and 3.1 mm (run) per half frame; feet reach their targets at the smallest and largest body settings. Broom grip checked only at the default body. Clothing during movement checked by eye only. Rendering rule from the project lead: test renders must not use all of the CPU, must use the GPU, and take at most 1 second per frame; use child-base/render_gently.ps1 and never several renders at once. Next: user review, then Harry's hair, glasses, scar and settings. No running jobs.
36. Broom riding redone (22 December 2026, Claude): the project lead rejected the single flying cycle from step 35 (standing pose, level broom). Replaced by five: Base Broom Hover, Cruise, Fast, and Side Idle and Side Cruise with both legs on the left. Poses follow joint angles measured on four reference drawings, kept with the joint drawings in private/references/broom-riding (stock images, local only). The broom is 1.40 m long for a 1.45 m child. Checked: loops close; hands within .2 cm of the grip and feet on target from the smallest to the largest body; boots never cross. Known: the handle presses into the trouser cloth at the seat, and in the side rides a boot touches the other trouser leg slightly. Idle, walk and run unchanged. Next: user review, then Harry's hair, glasses, scar and settings. No running jobs.
37. Hair system, Harry and Hermione (22 December 2026, Claude): hair and eye colour only, on the unchanged base body. Hair is made of locks that follow guide curves people can edit; sliders for swing, wind, curl and width sit on a ball beside the head; hair.py holds the two styles and new_child.py uses them. Files: assets/characters/harry/Harry.blend, assets/characters/hermione/Hermione.blend, child-base/README.md (Hair), child-base/cycles/Hair test.mp4. Descriptions of both characters, from this book and the original books, are now in character-descriptions (Harry's moved there from the place named in step 34). Checked: hair follows the head; scalp stays covered at the ends of every face slider; wind loops exactly; both work when linked into a shot; about .6 s per test frame. Known: in the base cycles up to .25% of the points of Hermione's hair still enter the shirt; hair does not avoid hands, the broom or other characters; the base cycles do not move the hair sliders. Both still wear the Chaos Legion uniform; Hermione needs her own army's. Next: user review, then glasses, scar and Hermione's uniform. No running jobs.
38. Hair and eye colour for the whole Chapter 78 cast (22 December 2026, Claude): the 26 other pupils named in the battle, each in its own folder in assets/characters (lineup in Cast.png), on the unchanged base body. Skin colour also set for Dean, Zabini, Padma, Parvati and Nita. hair.py now has reusable building blocks (short, cropped, long, tied, plait, tail) and combed-flat locks that do not swing. Descriptions with sources, and with our own design choices marked, are in character-descriptions. Adults in the stands are left out: spectators are deferred in resources/pilot-assets.md and there is no adult base. Checked: wind loops; hair against the shirt in all eight base cycles, at worst .6% of points inside; about .6 s per test frame. Known: all 28 wear the Chaos Legion uniform; faces and bodies are all the base's. Next: user review, then the Dragon and Sunshine uniforms, builds and faces. No running jobs.
39. Dragon Army and Sunshine Regiment uniforms (22 December 2026, Claude): same camouflage, as in the book, with a flame patch and blue ribbon for Dragon, a smiley patch and yellow ribbon for Sunshine, and Dragon's padlocked left glove from chapter 78 with sliders for the glove and the padlock. assets/characters/uniform/armies.py dresses a finished character without touching hair or other edits; the 7 Dragon and 10 Sunshine characters are done, Chaos files are unchanged. Patches drawn by make_patches.py; prompts for an AI picture tool are in Patch prompts.md. Earlier versions of the 17 files are in private/backups/2026-12-22/before-army-uniforms. Checked: nothing else in the files changed; the padlock stays on the strap in all eight base cycles; body sliders, switches, linking and new children work. Known: in Base Broom Side Idle the padlock goes into the sleeve. Not made: the green glasses of Chaos and Dragon. Next: user review, then builds and faces, glasses. No running jobs.
40. Wands, and one shared base for everyone (22 December 2026, Claude), at the project lead's request that changes on a base model reach everything made from it. assets/props/wands/Wands.blend: one base wand mesh and one detail tool; Harry, Hermione, Draco, Ron and Neville have their own slider values, everyone else uses the plain wand because no description was found. Sources and our own choices are in its README. All 28 characters and Child Cycles.blend are now linked to child-base/Child Base.blend (library overrides) instead of copies; army, colours, wand and body are sliders on the gear, and only sliders, colours and hair guides belong to a character. This replaces the note in step 32 that finished children are copies. Newly added parts need one run of child-base/Refresh characters.cmd. The first wand grip was rejected by the project lead as unnatural; it was rebuilt from three references (local only, private/references/wand-grip): wand diagonal across the palm, first finger and thumb along it, joints drawn in child-base/Wand hold.png. The finger joints were moved onto the bend rings of the mesh; the first finger's tip joint had moved no skin before. Checked: base edits (shape, colour, slider, bone, wand, hold) reached every character and kept their own values; cycles unchanged except the fingers. The cycle videos still show the old fingers. Previous files in private/backups/2026-12-22/before-linked-base. Next: user review, then the forest set and spells. No running jobs.
41. Storyboard started (22 December 2026, Claude), at the project lead's request. First step: the Chapter 78 battle cut into 16 scenes, about 5:55, in episodes/pilot/storyboard/Scenes.md, with who, page, first timing, what is ready, which placeholders are enough, and where all 22 book passages went. The adults watching, Harry's potion theory and everything after the battle are left out; these are proposals for the project lead to confirm. Next: placeholder shapes, then storyboard pictures with the existing characters. No running jobs.
42. First storyboard finished (22 December 2026, Claude): 23 pictures for the 16 scenes, on one page in episodes/pilot/storyboard/Storyboard.png, each with its own editable Blender scene (scene 16 is a flat title card). All 28 characters are linked, plus 42 placeholder shapes in Placeholders.blend. How to change a picture: README.md there. Checked: every scene opens with no missing files, and drawing a saved scene again gives the same picture. Camera angles, staging and seconds are proposals. Next: project lead's review, then a timed version with subtitles (animatic). No running jobs.
43. Composition pass on the storyboard (22 December 2026, Claude), at the project lead's request. Twelve practices are listed in episodes/pilot/storyboard/Composition.md and applied to every Blender scene: new staging, cameras, light and focus blur, plus two new pictures (2b the padlock, 5b what Goyle saw), now 25. At the project lead's direction the camera should use freedoms a real one lacks: changing focus and aperture, and impossible moves. One move per picture is planned there and on Storyboard.png; none is animated yet. The first version is in private/backups/2026-12-22/storyboard-first. Next: project lead's review, then the timed version with subtitles, where the moves are animated. No running jobs.
44. Timed video of the pilot (22 December 2026, Claude), at the project lead's request: episodes/pilot/animatic/Pilot video.mp4, 4:11, 25 pictures, 51 short English subtitles, no sound yet. The camera, focus, spells and people now move inside the storyboard scenes (frame 0 is still the storyboard picture), with three helpers a person can grab to change a camera move. Words and lengths are in lines.txt there; how to change things is in its README. Test quality: 960 x 540, 12 pictures a second, at most 0.72 s per frame at about 22% CPU. Checked: whole video viewed at one picture a second; all scenes open with no missing files. Known: falls are stiff, most actions are single poses, spells and forest are placeholders. Next: project lead's review of story and timing, then music, the other five subtitle languages, and real action animation. No running jobs.
45. Scene corrections, one scene at a time but each applied to all scenes (22 December 2026, Claude; project lead's rule). Correction 1: a spell goes in a straight line out of the wand, and the wand points at the place it hits. stage.py: aim() now turns the arm until the wand itself points at the place, and cast() starts the spell at the end of that child's real wand and fastens it to the hand. Before: 10 to 39 degrees off, and up to 3 cm away from the wand. Now, measured on the wand models in the 7 scenes with spells from a visible wand (2, 4, 4b, 9, 10b, 13, 14): 0.1 degrees or less and 0.1 cm. Only scene 2 is rendered again; scenes 4, 9, 10, 13, 14 and Pilot video.mp4 still show the old spells until they are rendered. join.py can now make single scene videos (add the scene numbers). No running jobs.
46. Scene 2 restaged (22 December 2026, Claude; project lead's correction 2, with three ring-exchange pictures saved in private/references/glove locking): the soldier gives the left hand palm down, Draco holds it from below and points the wand at the padlock. New tools in stage.py for any scene where hands meet: put_hand() (wrist at an exact place, palm turned as asked), point_wand() and fingers(). Draco works without a glove here, since in the book Draco's own glove is locked last; it also keeps the two hands apart to the eye. Checked: the spell leaves the wand tip in line (0.0 degrees, 0.0 cm), the hands drift at most 0.3 cm against each other. Scenes 2 and 2b rendered, slowest frame 0.62 s. Pilot video.mp4 still has the old scene 2. No running jobs.
47. Look-at point in the base rig (22 December 2026, Claude; project lead's request): control look_at, one point that both eyes aim at (child-base/look_at.py; guide in child-base/README.md). It works as soon as it is moved, stays in place while head and body move, can follow an object, and stops the eyes at the edge of the socket. Added to Child Base.blend and passed on with refresh.py to all 28 characters and Child Cycles.blend. Checked: eyes meet the point within 0.05 degrees on all 28; scenes 2, 5, 8 and 13 look exactly as before (0 changed pixels). stage.py has eyes(place) for scene scripts. The scenes do not use it yet. Copy from before: private/backups/2026-12-22/before-look-at. No running jobs.
48. Eyes aim at what each character looks at, in all pilot scenes (22 December 2026, Claude; project lead's go-ahead). stage.py: look(place) now also puts the look-at point there; the eyes take about 12 degrees up or down and 20 sideways, and the head does the rest. look(place, part, eyes=other place) lets the eyes aim elsewhere; in side views a target a little towards the camera shows the iris (scenes 2 and 15). Head targets corrected in scenes 1, 2, 4b, 6 and 15. All 24 scene files and their movement rebuilt; spells measured again: still in line. Only scene 2 rendered (typical 0.48 s, slowest frame 1.15 s, which is over the 1 s limit). The other videos show the old eyes until they are rendered. Characters without a look() line, mostly runners, still look straight ahead. Copy from before: private/backups/2026-12-22/before-eyes. No running jobs.
49. Effort face in the base (22 December 2026, Claude; project lead's correction, with two weightlifting photographs saved in private/references/effort face): new sliders Teeth, Strain, Sweat L and Sweat R (child-base/effort.py; guide in child-base/README.md). Passed on to all 28 characters and Child Cycles.blend. Checked: the face seen on nine pupils; with the new sliders at 0 the base face is unchanged (0 pixels, two expressions). Used in scene 2 (Draco strains while locking, then lets go worn out; the camera now goes lower and in front of the face), scene 10 (Daphne) and scene 13 (Hermione). Only scene 2 was rendered: 120 frames, typical 0.41 s, slowest 0.49 s. Backup: private/backups/2026-12-22/before-effort.
50. Harry's scar (22 December 2026, Claude; project lead's decision to differ from the books, with two drawings saved in private/references/scar): a branching bolt of white light with a pink glow (child-base/scar.py, guide in child-base/README.md). It is an editable line in Harry.blend; the glow follows it, and its strength can be keyframed. The project lead wants it later even more like real lightning. In all six pictures with Harry. Scene 2 accepted; scene 3 rendered as it was, with the scar: 216 frames, slowest 0.51 s. Seen there, not changed: the acorns float beside Gingersnap's hands. Backup: private/backups/2026-12-22/before-scar.
51. Harry's scar corrected (22 December 2026, Claude; project lead's correction, marked picture saved in private/references/scar): soft red outline as in the first version, no white or pink, no stronger setting; the inside is the real skin, left free by the red. Same line, still editable. All six pictures with Harry made again; scene 3 rendered again.
52. Green safety glasses and acorns (22 December 2026, Claude; project lead's corrections, photograph saved in private/references/green glasses): one curved see-through green piece with a nose notch and broad arms, without the brand name (storyboard/glasses.py). Dragon's copies have a brass edge, so the armies can be told apart. In scenes 3, 5b, 11b, 12 and 14; the camera in scene 12 now stops just before the glass. Acorns lie in cupped hands in scenes 3 and 6 (new Child.cup() in stage.py). The scar was accepted as it is. Only scene 3 rendered: slowest 0.45 s. Backup: private/backups/2026-12-22/before-glasses.
53. Full pilot video made again with all corrections so far (22 December 2026, Claude): 4:11, 25 pictures, all scene videos too. film.py now keeps faces smooth in scenes with more than three people and only makes the clothes rougher; before, the rough skin covered Harry's scar and squared the eyes. The camera in scene 11 stops at Harry's glass, as in scene 12. Slowest frame 0.59 s, CPU at most 25%. No music yet; the subtitles still have the old words.
54. Scene 5: Goyle now shows the goggles with the hands as in the user's photo (22 December 2026, Claude): two rings around the eyes, fingers open, padlock visible. New Child.goggles() in stage.py, usable for every child. Scene 5 rendered again, storyboard page and full pilot joined again. Typical frame 0.42 s; one frame took 1.22 s, over the 1 s limit; in a second render other frames were slow (up to 1.41 s), so the cause is not a certain frame. Backup: private/backups/2026-12-22/before-goggles-gesture.
55. Scene 5, Goyle's memory: Harry now wears the green glasses like the others (22 December 2026, Claude). All other scenes checked: in 11 and 12 the right people wear them. Open: in scene 4, the moment Goyle remembers, nobody wears them. Rendered again, slowest frame 0.53 s; full pilot joined again. Backup: private/backups/2026-12-22/before-harry-goggles.
56. Scene 3 made new, on the user's request (22 December 2026, Claude): Tess flies guard around the friends instead of hanging still; lowest point of the boots 5.74 m; the camera follows. Scene is now 12 s instead of 9 s, so the pilot is 4:14. New tools fly() and search() in moves.py. Forest and ground greener, fog now from 15 to 36 m and complete there (before: 5 to 38 m, 82%); one shared node group "Forest fog" in Placeholders.blend, new forest_look.py. All scenes rendered again. Open: spies could be shown in the forest. Backup: private/backups/2026-12-22/before-guard-flight.
57. On the user's request (22 December 2026, Claude): Harry, Tracey and Zabini wear the green glasses in scenes 3 (second half) and 4, where Goyle sees them. Tess's wand points where Tess looks (within 3 degrees). Collarbones follow the arms in Child Base.blend, so in all 28 characters (new shoulder.py, sliders Shoulder follows L and R; not while the hand box is dragged); T-shirt fully hidden under the uniform. The tools in stage.py allow for it, so wands and hands still meet their targets. All 24 scenes built and rendered again. Backup: private/backups/2026-12-22/before-collarbone and before-goggles-on-three.
58. Full storyboard (22 December 2026, Claude), on the project lead's request after a comparison with the book: 46 pictures instead of 25, about 6:43. No time limit any more. New: Hermione's fear (1b), Goyle and Dylan take off (2c), Tess's alarm (3c), the false attack (3d), Neville's shaking hands (4c), the report in book order (5, 5d), Susan breaks the wall, fire, Neville's dive (7b-7d), the duel (8b, 13, 13b), the leap, Daphne thrown down, the kick (10, 10c, 10d), the fight for the glasses (12b), the end of the battle (14-14c), the walk home (15b). Left out for now by the project lead: adults, potion research, challenge, rules, odds, what the glove does. Some older pictures have new numbers: 5 is 5c, 10 is 10b, 10b is 10e, 13 is 13c, 13b is 13d, 14 is 14d. Dylan no longer appears after his fall; the two halves of Chaos stay apart in scene 12. Subtitles are a setting now (track in the mp4 and .srt files), never in the picture. The 21 new pictures do not move yet; the film shows them as stills. Backup: private/backups/2026-12-22/before-full-storyboard.
59. New spells (22 December 2026, Claude), after two corrections from the project lead: spells are not light sabers, and the wand points at the target in every cast. A spell is now a small ball of magic that flies, with curling wisps, sparks and a short trail; before, it was a solid bar. The sword charm (Most Ancient Blade) stays a sword of light, but with a real sword shape: flat, pointed, with a guard and a burning edge. Made by storyboard/spells.py; all 17 pictures with spells or blades were built again. Measured: 21 spells from wands, angle between wand and target 0.0 degrees, also while the spell flies; in scene 9 three wands follow Neville down. In 8b and 13b the spells now fly at the opponent instead of past. The one other spell, the enemy's in scene 9, comes from outside the picture. Backup: private/backups/2026-12-22/before-new-spells.
60. Magic effects for the spells of the pilot (23 December 2026, Claude), on the project lead's request: every spell looks different, with particle systems and flashes of light. 14 spells and Harry's sunlight potion, each cast in its own scene: assets/effects/spells (guide in README.md there, videos/, All spells.mp4, Spells.png). Two corrections on the way: a flash is realistic light (white-hot, soft coloured glow, gone in a few frames), never a pointed star; and who casts in a fight stands in an attack stance. People, wands and forest now take the colour of a lamp: node group "Magic light" in Child Base.blend, Wands.blend and Placeholders.blend (magic_light.py; run it again if one of these is ever rebuilt from its script). Checked: scenes without spell lamps look exactly as before (scene 2, two frames, 0 pixels different). Measured when the spell leaves: 16 casts, angle between wand and target at most 0.03 degrees (Colloportus not measured; there the wand draws signs). All frames under 0.6 s in the final drawing. Mistake on the way, repaired: a check ran storyboard/spells.py on Wands.blend; the file was restored from the backup, and that script now refuses any file but Placeholders.blend. Looks that the book does not describe are our own design. Not made, because they are not in the storyboard: Quiescus, Steleus. Goyle stands here instead of flying. The new effects are not in the pilot scenes yet. Backup: private/backups/2026-12-22/before-magic-light.
