# Contributing to TheHPMOR

The project welcomes contributors to the reusable production pipeline, original shareable 3D assets, documentation, editing and animation workflows.

## Getting started

1. Read [PLAN.md](PLAN.md) and select a small task from the project issues or discuss your proposed contribution with the project maintainer.
2. Install Git LFS and the documented production tools. Start with Blender and the sample production files as they become available.
3. Create a branch for the task and work in the assigned asset, shot or tool. Submit a pull request with a preview, editable source and a clear explanation of the change.

## Production requirements

- All submitted assets and tools must be human-friendly to edit and execute. Use descriptive file names, organized Blender collections and objects, readable source code and documented dependencies.
- Provide editable production source alongside final renders. Preserve approved human edits during regeneration.
- Provide the asset author, source, applicable license, required attribution and permissions. Only submit material that may be distributed with the project. Keep the source novel and restricted adaptation material local.
- The first technical demonstration and pilot use instrumental music only. Original music must include an editable score or MIDI and the corresponding production source.
- Register publicly downloadable external assets in `download_manifest.json` and place downloaded copies under `external/`. Include the source URL, local path, exact file size, SHA-256 checksum and license information. Keep render output, temporary files, caches and local-only material out of Git. Use Git LFS for original project-created binary source files that need version control.

The project maintainer reviews the technical, creative and licensing requirements before accepting contributions.
