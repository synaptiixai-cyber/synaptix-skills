---
name: interactive-3d-viewer
version: 2.0.0
description: >
  Global Procedural 3D Rendering & Studio skill powered by Three.js (r169). Builds
  museum-grade, physically coherent, PBR-lit interactive 3D models and teardowns across
  industrial/consumer products, architecture & solar studies, molecular/STEM/anatomy
  models, quantitative 3D surfaces, aerospace/mechanical assemblies, and historical
  artifacts — with real-time studio IBL lighting, Staged Explode View, Shell-Only X-Ray
  & Cross-Section Slice planes, 2-column anti-collision SVG leader-line callouts, part
  isolation, clickable engineering specs, domain sliders, and PNG export.
  Use for 3D rendering, product teardowns, architectural massing, molecules, data
  surfaces, and inspectable PBR hardware studios.
  NOT for "how does this mechanism work" cycle-driven animated engineering drawings
  (use kinetic-3d-blueprint) or static 2D charts/cards (use synaptix-explainer).
risk: none
env_required: []
tags:
  - 3d
  - threejs
  - webgl
  - procedural-3d
  - pbr-rendering
  - visualization
  - architecture
  - science
  - product-design
author: Synaptix
---

# Procedural 3D Craftsmanship (v2.0)
## Global Skill Specification — Three.js PBR Rendering, Procedural Geometry & Interactive Studios

### 1. Mission & Routing Boundary

Create exceptional, technically credible, visually sophisticated 3D renders using procedural construction with Three.js (r169) and zero external 3D asset downloads.

- **Use `interactive-3d-viewer`** when the user wants a **3D PBR studio render, exploded product teardown, architectural/solar model, molecular/anatomical specimen, quantitative 3D surface, historical reconstruction, or visually realistic hardware showcase**.
- **Use `kinetic-3d-blueprint`** instead when the user asks **"how does X work" / "explain the mechanism / cycle"** for a moving mechanical/physical machine (seatbelt retractor, engine, pump, lock, gearbox, clutch, valve, escapement) where crisp ink-outlined cutaway engineering drawings, phase-by-phase scrubbable cycles, and live instruments tell the story better than dark PBR rendering.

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
  **NEVER call `save_workspace_file` for `.js` files** (`.js` is rejected by the scratchpad and wastes a full turn) and do **not** call `assemble.py` with empty `inputs` — pass all fields (`title`, `subtitle`, `eyebrow`, `theme`, `controls_html`, `scene_js`, `summary`) directly in a single `run_script` call so the skill completes in 2 turns.
  `scripts/assemble.py` validates JS syntax/brace balance, DOM ID consistency (`controls_html`/`overlay_html` vs `getElementById`), and CSP safety, returning the live interactive `html_app` immediately. If `assemble.py` reports `issues`, fix all of them in one pass and re-call once.

---

### 3. Universal Construction Philosophy

#### 3.1 Understand Before Constructing
Before writing geometry, mentally decompose the subject into:
- Primary silhouette, proportions, and scale (~`4–10` scene units across).
- **5–9** independently addressable `THREE.Group` sub-assemblies.
- **Outer shells vs. inner assemblies:** mark outer casings/housings/panels with `shell: true` and assign `stage: 0` (shells), `stage: 1` (mid-assemblies), `stage: 2` (inner core) so Staged Explode, X-Ray Shell, and Shell-Only Cross-Section Slice reveal internals cleanly without slicing internal hardware in half.
- Material classifications and functional surface contrast.
- Elements deserving real-time animation, cross-section inspection, or parametric interaction.

#### 3.2 Procedural Technique Selection

| Construction Requirement | Preferred Three.js / `studio.geo` Technique |
| --- | --- |
| Axis-aligned shafts, drums, bores | `studio.geo.xCyl(r, h)` / `yCyl(r, h)` / `zCyl(r, h)` (never guess cylinder rotations!) |
| Rotational housings & hollow cowlings | `studio.geo.lathe([[r, y], ...], seg)` (explicit outer + inner wall profiles) |
| Gears, ratchets, pawls, springs | `studio.geo.gearGeometry`, `ratchetGeometry`, `pawlGeometry`, `springGeometry`, `spiralSpringGeometry` |
| Extruded ribs, plates, brackets | `studio.geo.hull([[x, y], ...], depth, bevel)` or `ExtrudeGeometry` |
| Rounded enclosures & housings | `studio.geo.roundedBox(w, h, d, r, seg)` or `new studio.RoundedBoxGeometry(w, h, d, seg, r)` |
| Pipes, cables, manifolds, arcs | `studio.geo.sweep([[x, y, z], ...], r)` or `studio.geo.arc(r, a0, a1, tubeR)` |
| Repeated identical parts (>= 12) | `studio.geo.instancer(geo, mat, count)` (bolts, blades, louvers, mullions, bonds) |
| Parametric / data / terrain surfaces | `BufferGeometry` vertex computation + `computeVertexNormals()` |
| Volumetric flow / field particles | `Points` with per-vertex colors |
| Articulated mechanisms | Nested `THREE.Group` hierarchies with explicit local pivots |

---

### 4. Verified `studio` Framework API (v2.0 — Obey Exactly)

Do not assume methods exist beyond what `templates/viewer.html` provides. Inside `function buildScene(studio) { ... }`, the exact verified API is:

- `studio.THREE` — Full Three.js r169 namespace (`three.module.min.js` via jsDelivr).
- `studio.RoundedBoxGeometry` — Built-in zero-fetch `RoundedBoxGeometry(width, height, depth, segments, radius)` (integer `segments` e.g. `4` comes **before** bevel `radius` e.g. `0.06`).
- `studio.geo` — Built-in procedural geometry kit (**IMPORTANT:** every geometry helper below returns a **`THREE.BufferGeometry`**, NOT a `THREE.Mesh` — always wrap in `new THREE.Mesh(studio.geo.yCyl(...), mat)` before setting `.position`/`.rotation`/`.material` or adding to a `THREE.Group`; only `instancer(...).done()` returns an `InstancedMesh`):
  - `xCyl(r, h, seg=28, open=false)`, `yCyl(r, h, seg=28, open=false)`, `zCyl(r, h, seg=28, open=false)`
  - `roundedBox(w, h, d, r=0.06, seg=4)`
  - `lathe(pts, seg=36)` — `pts` as `[[r, y], ...]`
  - `sweep(pts, r=0.05, seg=48, closed=false)` — `pts` as `[[x, y, z], ...]`
  - `arc(r, a0, a1, tubeR=0.04, seg=32)`
  - `hull(pts, depth=0.2, bevel=0.02)` — extruded 2D shape centered on Z
  - `gearGeometry(teeth=18, outerR=1, rootR=0.82, depth=0.24, boreR=0.22)`
  - `ratchetGeometry(teeth=16, outerR=1, rootR=0.78, depth=0.24, boreR=0.22, ccw=true)`
  - `pawlGeometry(len=0.85, width=0.22, depth=0.18, hook=0.18)`
  - `springGeometry(radius=0.28, length=1, turns=6, wireR=0.032)`
  - `spiralSpringGeometry(rIn=0.16, rOut=0.85, turns=3.5, wireR=0.028)`
  - `instancer(geo, mat, count)` — returns `{ mesh, set(i, pos, rot, scale, color), done() }`
- `studio.rng(seed)` — Deterministic Mulberry32 PRNG (`0..1`) for reproducible surface/terrain/particle generation.
- `studio.assembly` — Root `THREE.Group`. Add **all** model sub-assemblies here. `studio.finalize()` automatically:
  1. Centers XZ and rests bottom at `y = 0` (`ground_model: true`) or centers Y at origin (`ground_model: false`).
  2. Preserves single-part material references in place (only clones materials shared across >1 registered part), wires shell-aware `clippingPlanes` + shadows, calibrates shadow frustum, and builds all 4 camera presets (`Iso`, `Front`, `Side`, `Top`).
  3. Builds the Component Inspector sidebar, visibility toggles, **Isolate** mode, Raycaster hover/click highlighting, and **2-column anti-collision SVG leader-line callouts**.
- `studio.registerPart({ id, name, category, role, specs, group, explodeVec, stage, shell, labelAnchor })`
  - Register **5–9** meaningful assemblies.
  - `specs`: `{ "Key": "Value" }` (2–4 authentic technical specs; never fabricate measured data).
  - `explodeVec`: `new THREE.Vector3(dx, dy, dz)` along true axial, radial, or floor separation axes.
  - `stage`: optional integer (`0` outer shells, `1` mid-assemblies, `2` inner core; default `0`) for staggered peel-back explode with 50% overlap and gentle camera pullback.
  - `shell`: optional boolean (default `false`). Mark outer housings/casings/enclosures `shell: true` to unlock **X-Ray Shell** and **Shells-only Cross-Section Slice** automatically!
  - `labelAnchor`: optional local `THREE.Vector3` (auto-derived from part bounding box if omitted).
- `studio.setPartOpacity(partId, opacity)` — Safely updates opacity (`0..1`) on all meshes of a registered part (restores original opacity at `1`).
- `studio.setShellXray(booleanOrOpacity)` — Toggles or sets opacity (`0..1`) on all `shell: true` parts (or all parts if none marked `shell: true`).
- `studio.textures` — Local procedural `CanvasTexture` generators (zero external network fetches):
  - `studio.textures.brushedMetal(baseHex, streakHex)`
  - `studio.textures.carbonFiber(baseHex, weaveHex)`
  - `studio.textures.concrete(baseHex)`
  - `studio.textures.wood(baseHex, grainHex)`
  - `studio.textures.blueprintGrid(bgHex, lineRgba)`
- `studio.setSunPosition(hour)` — Calibrated solar arc (`5.5–20.5` hours) updating directional sun azimuth, elevation, color temperature, and cast shadows.
- `studio.disposeGroup(group)` — Recursively disposes geometries and materials inside a group before dynamically rebuilding parametric geometry.
- `studio.onUpdate((dt, elapsed) => { ... })` — Frame-rate-independent animation hook (`dt <= 0.05s`). Reuse pre-allocated vectors/matrices; avoid per-frame allocations.
- `studio.onReset(() => { ... })` — Restores custom domain controls & parameters when the user clicks **Reset**.
- `studio.selectPart(partId)`, `studio.setCameraPreset('iso'|'front'|'side'|'top')`
- Direct access: `studio.scene`, `studio.camera`, `studio.renderer`, `studio.controls`, `studio.keyLight`, `studio.rimLight`, `studio.ambientLight`, `studio.clipPlanes`.

---

### 5. Material Science, Lighting & Composition

- **Classify every surface before assigning materials** (`MeshStandardMaterial` / `MeshPhysicalMaterial` under built-in procedural softbox studio IBL + `ACESFilmicToneMapping`):
  - Metals (titanium, brushed aluminum, stainless steel): `metalness: 0.80–0.92`, `roughness: 0.20–0.38`, optional `studio.textures.brushedMetal()`.
  - Carbon fiber composite: `studio.textures.carbonFiber()`, `metalness: 0.25`, `roughness: 0.42`, `clearcoat: 0.4`.
  - Architectural glass / acrylic: `MeshPhysicalMaterial` with `transparent: true, opacity: 0.28–0.42, roughness: 0.06, metalness: 0.05, clearcoat: 1.0`. **NEVER use `transmission:`** (triggers multi-pass WebGL stalls; rejected by `assemble.py`).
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

Built-in studio controls (already wired in `templates/viewer.html`): **Staged Explode View (0–100%)**, **Cross-Section Slice (Off / X / Y / Z + Shells/All scope + offset)**, **Camera Presets (Iso / Front / Side / Top)**, **Labels / X-Ray Shell / Wireframe / Turntable / Stage Grid toggles**, **Component Visibility + Isolate + Inspector Card**, **Reset**, and **Export PNG**.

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
3. **Never** use `transmission:` on `MeshPhysicalMaterial` (causes multi-pass WebGL stalls) and **never** call non-existent `THREE.GearGeometry` / `THREE.RoundedBoxGeometry` — use `studio.geo.*` and `studio.RoundedBoxGeometry`.
4. **Never** fabricate measured scientific, financial, or historical data; clearly label illustrative models or interpretive reconstructions.
5. **Never** create decorative, non-functional UI controls — every slider/selector must visibly drive scene state (use `studio.setPartOpacity` / `studio.setShellXray` for transparency controls) and restore cleanly inside `studio.onReset(...)`.
6. **Always** instance repeated elements (`studio.geo.instancer` / `InstancedMesh`), reuse shared geometries/materials, reuse scratch vectors inside `onUpdate`, and call `studio.disposeGroup(...)` when dynamically regenerating meshes.
7. **Always** verify internally before calling `scripts/assemble.py`:
   - Silhouette, wall thickness, clearances, shared local axes (`xCyl`/`yCyl`/`zCyl`), and zero unintended intersections or floating parts.
   - Distinct, physically plausible PBR materials and legible lighting across all 4 presets.
   - Clean, non-colliding staged `explodeVec` (`stage: 0 / 1 / 2`) and `shell: true` tagging on outer housings.
   - Exact matching DOM IDs between `controls_html`/`overlay_html` and `document.getElementById(...)` in `scene_js`.
   - Zero syntax errors and clean pass through `scripts/assemble.py` static validation.
