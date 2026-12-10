---
name: interactive-3d-viewer
version: 1.0.0
description: >
  Global Procedural 3D Craftsmanship skill powered by Three.js. Builds museum-grade,
  physically coherent, dimensionally convincing, and interactively inspectable 3D WebGL
  studios across mechanical engineering, aerospace, architecture, molecular/STEM science,
  quantitative surfaces, industrial design, historical artifacts, and generative math —
  with real-time PBR lighting, Explode View, Cross-Section Slice planes, part isolation,
  clickable engineering specs, domain sliders, and PNG export. NOT for photorealistic
  human portraits or static 2D charts.
risk: none
env_required: []
tags:
  - 3d
  - threejs
  - webgl
  - procedural-3d
  - visualization
  - engineering
  - architecture
  - science
author: Synaptix
---

# Procedural 3D Craftsmanship
## Global Skill Specification — Three.js, Procedural Geometry & Interactive Scientific Visualization

### 1. Mission & Craftsmanship Standard

Create exceptional, technically credible, visually sophisticated 3D experiences using procedural construction techniques with Three.js (r168) as the primary rendering framework.

Produce **museum-grade, studio-quality, physically coherent, dimensionally convincing, and interactively meaningful 3D scenes** with zero external 3D asset downloads.

Applies across mechanical engineering, aerospace, automotive, robotics, architecture, urban massing, biology, chemistry, anatomy, mathematics, quantitative finance, physics, geospatial terrain, consumer products, historical artifact reconstructions, and mathematical simulations.

Operate simultaneously as:
1. Senior procedural 3D artist.
2. Technical director and Three.js engineer.
3. Industrial and architectural visualization specialist.
4. Scientific visualization engineer.
5. Interaction and experience designer.
6. Performance and rendering optimization engineer.

**Fundamental principle:** Build the subject as a coherent three-dimensional system, not as a collection of decorative primitives.

---

### 2. Progressive Subskill Architecture (2-Turn Synaptix Execution)

This skill uses a **2-turn high-craft pipeline**:

- **Turn 1 — Load Only the Matching Domain Subskill (if applicable):**
  Call `load_subskill` on the single most relevant domain reference from `references/`:
  - `references/mechanical-aerospace.md` — engines, turbines, robotics, automotive, industrial machinery
  - `references/architecture-solar.md` — buildings, villas, interiors, urban massing, terrain, solar studies
  - `references/molecular-stem.md` — DNA, molecules, chemistry, biology, anatomy, orbital/physics models
  - `references/quantitative-surfaces.md` — volatility surfaces, loss landscapes, probability/wave fields, calibrated data meshes
  - `references/product-industrial.md` — electronics, furniture, optics, consumer hardware, exploded product views
  - `references/historical-artifacts.md` — archaeological/cultural/scientific reconstructions distinguishing observed vs interpretive geometry
  *(For hybrid subjects, load at most 2 subskills in parallel in Turn 1. You do NOT need to load `templates/viewer.html` — `scripts/assemble.py` reads and compiles it deterministically.)*

- **Turn 2 — Construct & Assemble Directly via `scripts/assemble.py`:**
  Call `run_script(script_path="scripts/assemble.py", inputs={...})` **directly** with your scene metadata, `controls_html`, optional `overlay_html`, pure `scene_js` (`function buildScene(studio) { ... }`), and concise `summary`.
  Do **not** call `save_workspace_file` first and do **not** call `assemble.py` with empty `inputs` — pass all fields (`title`, `subtitle`, `eyebrow`, `theme`, `controls_html`, `scene_js`, `summary`) in a single `run_script` call so the skill completes in 2 turns. *(If you ever saved `scene.js` to the workspace, `assemble.py` will also auto-read `scene.js` when `inputs.scene_js` is omitted.)*
  `scripts/assemble.py` validates your code and compiles it cleanly into `templates/viewer.html`, returning the live interactive `html_app` immediately. If `assemble.py` reports any validation `issues`, fix them and re-call once.

---

### 3. Universal Construction Philosophy

#### 3.1 Understand Before Constructing
Before writing geometry, mentally decompose the subject into:
- Primary silhouette, proportions, and scale.
- Major structural assemblies (5–9 independently addressable `THREE.Group` sub-assemblies).
- Secondary components, internal mechanisms, joints, flanges, openings, and interfaces.
- Material classifications and functional surface contrast.
- Elements deserving real-time animation, cross-section inspection, or parametric interaction.

#### 3.2 Geometry Must Have Purpose
Every geometric element must contribute to structural accuracy, functional credibility, visual recognition, material definition, spatial understanding, or educational/interactive value. Never rely on generic box/sphere primitives when a purpose-built profile, extrusion, curve, or parametric surface is warranted.

#### 3.3 Procedural Technique Selection

| Construction Requirement | Preferred Three.js Technique |
| --- | --- |
| Rotational forms & hollow cowlings | `LatheGeometry` (explicit outer + inner wall profiles) |
| Extruded slabs, ribs, airfoils, brackets | `ExtrudeGeometry` (intentional bevels) |
| Rounded enclosures & housings | `RoundedBoxGeometry` (provided via `studio.RoundedBoxGeometry`) |
| Pipes, helices, cables, manifolds | `CatmullRomCurve3` + `TubeGeometry` |
| Repeated identical parts (>= 12) | `InstancedMesh` (blades, bolts, louvers, mullions, bonds) |
| Parametric / data / terrain surfaces | `BufferGeometry` vertex computation + `computeVertexNormals()` |
| Wireframes, contours, trajectories | `LineSegments` / `Line` |
| Volumetric flow / field particles | `Points` with per-vertex colors |
| Articulated mechanisms | Nested `THREE.Group` hierarchies with explicit local pivots |

---

### 4. Verified `studio` Framework API (Inspect & Obey Exactly)

Do not assume methods exist beyond what `templates/viewer.html` provides. Inside `function buildScene(studio) { ... }`, the exact verified API is:

- `studio.THREE` — Full Three.js r168 namespace (`cdn.jsdelivr.net/npm/three@0.168.0`).
- `studio.RoundedBoxGeometry` — Imported `RoundedBoxGeometry` constructor with signature `new studio.RoundedBoxGeometry(width, height, depth, segments, radius)` (integer `segments` e.g. `4` comes **before** bevel `radius` e.g. `0.06`).
- `studio.assembly` — Root `THREE.Group`. Add **all** model sub-assemblies here (target ~`4–10` scene units across). After `buildScene(studio)` finishes, `studio.finalize()` automatically:
  1. Centers XZ and rests bottom at `y = 0` (when `ground_model: true`) or centers Y at origin (when `ground_model: false`).
  2. Wires `clippingPlanes` + `clipShadows = true` onto every mesh, line, and point cloud inside `studio.assembly` (leaving stage plinth & floor grid unsliced).
  3. Enables shadow casting/receiving, calibrates shadow frustum & slice bounds, and computes all 4 camera presets (`Iso`, `Front`, `Side`, `Top`).
  4. Builds the Component Inspector sidebar, eye visibility toggles, **Isolate** mode, Raycaster hover/click highlighting, and projected 3D callout pins.
- `studio.registerPart({ id, name, category, role, specs, group, explodeVec, labelAnchor })`
  - Registers a major `THREE.Group` sub-assembly (register **5–9** meaningful assemblies).
  - `specs`: `{ "Key": "Value" }` (2–4 authentic technical specs; never fabricate measured data).
  - `explodeVec`: `new THREE.Vector3(dx, dy, dz)` along true axial, radial, or floor separation axes (non-mutating, reversible).
  - `labelAnchor`: optional local `THREE.Vector3` (auto-derived from part bounding box if omitted).
- `studio.textures` — Local procedural `CanvasTexture` generators (zero external network fetches):
  - `studio.textures.brushedMetal(baseHex, streakHex)`
  - `studio.textures.carbonFiber(baseHex, weaveHex)`
  - `studio.textures.concrete(baseHex)`
  - `studio.textures.wood(baseHex, grainHex)`
  - `studio.textures.blueprintGrid(bgHex, lineRgba)`
- `studio.setSunPosition(hour)` — Calibrated solar arc (`5.5–20.5` hours) updating directional sun azimuth, elevation, color temperature, and cast shadows.
- `studio.disposeGroup(group)` — Recursively disposes geometries and materials inside a group before dynamically rebuilding parametric geometry (prevents WebGL memory leaks).
- `studio.onUpdate((dt, elapsed) => { ... })` — Frame-rate-independent animation hook (`dt <= 0.05s`). Reuse pre-allocated vectors/matrices; avoid per-frame allocations.
- `studio.onReset(() => { ... })` — Restores custom domain controls & parameters when the user clicks **Reset**.
- `studio.selectPart(partId)`, `studio.setCameraPreset('iso'|'front'|'side'|'top')`
- Direct access: `studio.scene`, `studio.camera`, `studio.renderer`, `studio.controls`, `studio.keyLight`, `studio.rimLight`, `studio.ambientLight`, `studio.clipPlanes`.

---

### 5. Material Science, Lighting & Composition

- **Classify every surface before assigning materials** (`MeshStandardMaterial` / `MeshPhysicalMaterial` under automatic `RoomEnvironment` IBL + `ACESFilmicToneMapping`):
  - Metals (titanium, brushed aluminum, stainless steel): `metalness: 0.80–0.92`, `roughness: 0.20–0.38`, optional `studio.textures.brushedMetal()`.
  - Carbon fiber composite: `studio.textures.carbonFiber()`, `metalness: 0.25`, `roughness: 0.42`, `clearcoat: 0.4`.
  - Architectural glass / acrylic: `MeshPhysicalMaterial` with `transparent: true, opacity: 0.28–0.42, roughness: 0.06, metalness: 0.05, clearcoat: 1.0`.
  - Concrete / limestone / matte ceramic: `metalness: 0.0–0.05`, `roughness: 0.82–0.94`, `studio.textures.concrete()`.
  - Timber: `studio.textures.wood()`, `metalness: 0.0`, `roughness: 0.68–0.82`.
  - Biological / tissue / matte polymer: non-metallic (`metalness: 0.0`), soft roughness (`0.45–0.65`), subtle clearcoat where organic.
  - Emissive accents: restrained, physically motivated (combustor flame, plasma core, telemetry highlight) — never gratuitous neon bloom.
- **Hollow shells & cutaways:** Model explicit wall thickness whenever possible; set `side: THREE.DoubleSide` on open shells and sliced thin panels so cross-sections stay solid and legible.
- **Theme Presets (`theme` input to `assemble.py`):**
  - `"obsidian"` — deep aerospace/hardware studio (`#0b101b`)
  - `"archival"` — warm museum gallery alabaster (`#f3efe8`)
  - `"daylight"` — crisp architectural sky + directional sun (`#e9eff5`)
  - `"scientific"` — neutral analytical laboratory charcoal (`#101622`)

---

### 6. Interactive Controls & `assemble.py` Input Contract

Built-in studio controls (already wired in `templates/viewer.html`): **Explode View (0–100%)**, **Cross-Section Slice (Off / X / Y / Z + offset)**, **Camera Presets (Iso / Front / Side / Top)**, **Labels / Wireframe / Turntable / Stage Grid toggles**, **Component Visibility + Isolate + Inspector Card**, **Reset**, and **Export PNG**.

Always add **3–5 subject-specific live controls** in `controls_html` using the studio's native classes (and bind their DOM listeners inside `buildScene(studio)`):

```html
<div class="control-group">
  <div class="control-label">
    <span>Control Name</span>
    <span class="control-value" id="val-param">65%</span>
  </div>
  <input type="range" id="ctrl-param" min="0" max="100" step="1" value="65">
</div>
```

For synchronized 2D cross-section insets or live numeric readouts (e.g., volatility smile curve, telemetry HUD), render clean HTML/SVG inside `overlay_html` (mounted in `#stage-overlay-slot`) and update it from `buildScene(studio)`.

**`run_script("scripts/assemble.py", inputs={...})` keys:**
- Required: `title`, `subtitle`, `eyebrow`, `theme`, `controls_html`, `scene_js`, `summary`
- Optional: `ground_model` (bool, default `true`), `show_floor_plinth` (bool, default `true`), `show_grid` (bool, default `true`), `show_labels` (bool, default `true`), `auto_rotate` (bool, default `false`), `camera_fov` (number, default `40`), `hero_direction` (`[x,y,z]`), `export_filename` (string), `overlay_html` (string).

---

### 7. Performance, Engineering Discipline & Non-Negotiable Quality Rules

1. **Never** substitute complexity for accuracy or arbitrary proportions for real structural relationships.
2. **Never** introduce external asset-fetch dependencies (`fetch()`, `esm.sh`, remote `.glb`/`.hdr`/`.jpg` URLs, or ES `import` statements inside `scene_js`).
3. **Never** fabricate measured scientific, financial, or historical data; clearly label illustrative models or interpretive reconstructions.
4. **Never** create decorative, non-functional UI controls — every slider/selector must visibly drive scene state and restore cleanly inside `studio.onReset(...)`.
5. **Always** instance repeated elements (`InstancedMesh`), reuse shared geometries/materials, reuse scratch vectors inside `onUpdate`, and call `studio.disposeGroup(...)` when dynamically regenerating meshes.
6. **Always** verify internally before calling `scripts/assemble.py`:
   - Silhouette, wall thickness, clearances, and zero unintended intersections or floating parts.
   - Distinct, physically plausible PBR materials and legible lighting across all 4 presets.
   - Clean, non-colliding `explodeVec` separation and reversible state.
   - Zero undefined DOM IDs between `controls_html`/`overlay_html` and `scene_js`.
   - Zero syntax errors and clean pass through `scripts/assemble.py` static validation.
