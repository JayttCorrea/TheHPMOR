# TheHPMOR
Open series, free for everyone,  best fanfic of  Harry Potter turned into a series

## Project

TheHPMOR is a community-driven, AI-assisted animated series project based on *Harry Potter and the Methods of Rationality*. Blender is the main production and rendering software, and ChatGPT/Codex is the project's AI collaborator.

The first technical demonstration and pilot use visual storytelling and instrumental music. All production files, tools, assets and workflows must be organized for human editing and execution.

- [Production plan (REV0)](PLAN.md)
- [Contributor guide](CONTRIBUTING.md)

## Project status

The initial production plan and workstation setup are complete. The next milestone is a short Blender-rendered technical demonstration based on independently shareable material.

## Licensing and source material

The project aims to publish reusable production software and independently created assets under appropriate open licenses. Adaptation-specific material and public release depend on the necessary permissions. Contributions must have documented provenance and permission for their intended use. The original source PDF is maintained locally.

## Download public files

The [public download manifest](download_manifest.json) lists the source URLs, local destinations, file sizes, SHA-256 checksums and source information for externally hosted files. These downloads remain local and are excluded from Git.

From the project directory, with Python 3.9 or newer installed, run:

```sh
python download_assets.py
```

The script downloads every missing file, verifies its size and checksum, and skips verified existing files. It preserves files that differ from the manifest and reports a failed verification. To check local files without network access, run:

```sh
python download_assets.py --check
```

The original HPMOR PDF is listed first and uses the existing `hpmor.pdf` location for compatibility. New externally hosted files belong under `external/`. Each entry needs a direct HTTPS download URL, destination path, exact size in bytes, SHA-256 checksum and source/license information.

## Production resources

Browse the [resource catalog](resources/README.md) for Hogwarts maps, free model sources, neutral character bases and reusable pilot assets.
