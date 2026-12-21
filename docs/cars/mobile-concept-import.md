# fictional vehicle pack — import candidates

## status

this is a **research manifest, not a playable car pack**. it records five original concept-car models from [drcollect/collect-cars](https://github.com/drcollect/collect-cars) and gives each a fictional in-game marque/name. the source repository says that its models and images are CC BY 4.0; attribution and the licence link must travel with any imported copy.

**none of these five is registered in the LibreCorsa car picker yet.** the model files have not been copied into this repository, converted to the LibreCorsa ported-car rig, given physics profiles, or tested in-game. the names are proposed labels for the candidate designs, not claims about existing vehicles.

## candidate designs

| fictional marque | in-game name | source design | dimensions (L × W × H) | source triangles |
|---|---|---|---:|---:|
| Veyrion | VX-01 | Hypercar | 4.70 × 2.05 × 1.26 m | 196,500 |
| Ardane | W-88 | 80s Wedge | 4.40 × 1.93 × 1.21 m | 71,240 |
| Thalrix | RR-X | Rally-Raid | 4.60 × 2.10 × 1.79 m | 127,812 |
| Orivane | E-Proto | Endurance | 4.90 × 1.97 × 1.32 m | 247,752 |
| Kelvex | SL-1 | Streamliner | 5.20 × 1.63 × 1.29 m | 389,520 |

Compressed GLBs and corresponding preview images are named in `scripts/cars/sources/mobile-concept-candidates.json`. The source README also provides larger full-resolution GLBs; those are several megabytes each, so the compressed assets are the more sensible first import targets for a mobile build, subject to visual-quality testing.

## import gates

LibreCorsa does not select cars by display name alone. A picker entry needs a real GLB on the expected rig and a defined `VehicleModelId`. Its ported-car format expects a `CAR` root with measured wheel centres, tyre radius/half-width, steering and camera extras, plus `BODY`, `STEER`, per-corner wheel/rim/tyre nodes and hubs. The source pack documents Y-up glTF, metre units and a +Z nose, but that by itself does not create the rig metadata or the car's physics.

Each candidate therefore remains `playable: false` and has `physicsProfile: null` until its scale, wheel fitment, handling, cockpit sightline, mirrors, tyres and preview are validated. Reusing one generic physics model for five visibly different cars would make the roster misleading; physics must be measured/tuned rather than guessed.

## the 232-car target

the 232 target is **not complete**. five source candidates are not 232 vehicles, and a catalogue of 232 names that all point to one mesh would not meet the request. Every counted car must have a distinct credited model or a clearly identified legitimate variant, a correct image/name, a compatible physics mapping, and working wheel/camera setup. The manifest is the start of a lawful, testable import queue, not a claim that these cars are already in game.

## attribution

Concept models and preview images: **drcollect**, [Collect Cars](https://github.com/drcollect/collect-cars), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The eventual redistributed pack must preserve attribution, link the licence, and identify the changes made during conversion. The source viewer is separately licensed MIT and is not copied by this manifest.
