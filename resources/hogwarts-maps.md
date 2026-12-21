# Hogwarts maps and spatial references

These sources are starting references for the castle, surrounding grounds and Chapter 78 forest battlefield. The sources differ in details, orientation and scale. The film project will develop its own documented layout and consistent Blender scale after comparing them.

## Source catalog

| Priority | Reference | Coverage and value | Status |
| --- | --- | --- | --- |
| 1 | [J. K. Rowling's original Hogwarts sketch — British Library](https://artsandculture.google.com/asset/sketch-of-hogwarts-by-j-k-rowling/6QEJy8kFibqARg?hl=en) | Author's own arrangement of major landmarks, including the school, lake and grounds. Use as a primary spatial reference. | Viewing reference, rights reserved |
| 2 | [Hogwarts by LukeGki — Grounds and Hogsmeade](https://hogwartslukegki.wordpress.com/floor-plan-maps/grounds-hogsmeade/) | Detailed grounds map with source chapter annotations. Useful for locating the forest, castle, cliffs, lake, Quidditch grounds, access routes and Hogsmeade. | Independent book-based fan design, rights reserved |
| 3 | [Hogwarts by LukeGki — Floor Plan Maps](https://hogwartslukegki.wordpress.com/floor-plan-maps/) | Grounds, basement, dungeons, ground through seventh floors and towers. Useful for later interior layout, rooms, staircases and circulation. | Independent book-based fan design, rights reserved |
| 4 | [Harry Potter Lexicon — Hogwarts Castle, Floor by Floor](https://www.hp-lexicon.org/place/atlas-wizarding-world/atlas-of-hogwarts/hogwarts-castle-floor-floor-introduction/) | Harper Robinson's alternate architectural interpretation, organized by floor, revised after book seven. Provides a useful second layout and historical architectural reasoning. | Fan-drawn reference, copyright noted on source |
| 5 | [Harry Potter Lexicon — Hogwarts grounds](https://www.hp-lexicon.org/place/hogwarts-school-of-witchcraft-and-wizardry/hogwarts-grounds/) | Descriptions, source citations and discussion of orientation and landmark relationships. | Textual reference |
| 6 | [Harry Potter Lexicon — Hogwarts and Environs from the Books](https://www.hp-lexicon.org/place/atlas-wizarding-world/atlas-of-hogwarts/hogwarts-environs-books/) | Charles J. Mize's earlier map and reasoning about routes, lawns, the Willow and forest. It also draws on film-design imagery and predates Rowling's published sketch. | Alternate fan map, use for comparison |
| 7 | [Hogwarts by LukeGki — 3D Models](https://hogwartslukegki.wordpress.com/3d-models/) | Interactive castle and grounds previews, Minecraft and Tiny Glade interpretations, and 3D-print link. Useful for understanding three-dimensional massing and the relationship between maps and terrain. | Viewing reference, creator's original designs reserved |
| 8 | [Harry Potter Lexicon — Hogwarts Castle](https://www.hp-lexicon.org/place/great-britain-united-kingdom/scotland/hogwarts-castle/) | Room references, architectural information and descriptions of the castle's changing geography. | Textual reference |

The LukeGki site specifies that its own designs and images are reserved. Its maps and 3D previews belong in the reference catalog. Use the source material to inform independently developed project geometry and seek permission for direct reuse of copyrighted reference imagery or models.

## Known disagreement to keep visible

The older Mize map interprets the entrance as west-facing. The Lexicon's updated grounds description places it north-facing using the compass on Rowling's later sketch. The two interpretations are recorded here for evaluation before selecting the project's orientation.

These references are useful for relative position. Their map dimensions, elevations, room sizes, road distances and compass orientation need to be assessed before the production layout is established.

## Proposed production map layers

| Layer | Purpose |
| --- | --- |
| Grounds blockout | Castle footprint, lake, forest edge, pitch, hill and access routes. Establish the project's chosen scale and orientation. |
| Chapter 78 battle blockout | The forest clearing network, routes for the three armies, ambush locations, cauldron preparation site, elevated broomstick flight area and environmental obstacles. |
| Camera layout | Reusable flight corridors, ground paths, camera sightlines and representative wide establishing views. |
| Castle interior | Floor-by-floor modular layout for later episodes, based on the chosen production arrangement. |

Use metres throughout Blender. Begin with real-world reference dimensions for human height, doorways, stairs and trees, then derive distances required by the screenplay and camera staging. Keep architectural structure, terrain, trees, paths and annotations in separate named collections. Record the assumptions and selected source in a map decision sheet once the strategy has been agreed. The Chapter 78 forest can be refined independently while the wider topology is being evaluated.

## Priority for the first pilot

Chapter 78 is set in a forest near Hogwarts. A convincing, reusable woodland battlefield and broad grounds arrangement will establish most of its visual continuity. Detailed interiors, towers and exact floor plans can follow when they enter a planned shot.


## Local map collection

The 29 original map images are downloaded under `external/maps/`, with exact file links, source pages, dimensions, sizes and SHA-256 checksums in the [download manifest](../download_manifest.json). The original PNG, JPEG and animated GIF formats are preserved.

| Local folder | Files | Coverage |
| --- | ---: | --- |
| `external/maps/rowling/` | 1 | British Library copy of Rowling's annotated original sketch (369 × 512 pixels). |
| `external/maps/lukegki/` | 11 | Grounds and Hogsmeade, dungeons and basement, ground through seventh floors, and towers. The eight floor-plan GIFs are 1920 × 1528 and each has eight original animation frames. |
| `external/maps/lexicon/` | 17 | Harper Robinson's dungeons, kitchens, ground through seventh floors, eighth/ninth towers and tenth-floor Astronomy Tower, plus four alternative grounds and original maps. |

The total download size is approximately 27.3 MB. Use the original maps for visual reference and compare the different layouts when defining the film's own spatial design. The maps remain in ignored local storage and the Git repository contains their download links and attribution information.

To retrieve the collection on another workstation, run `python download_assets.py` from the project directory. The downloader checks every listed file and preserves existing files.
