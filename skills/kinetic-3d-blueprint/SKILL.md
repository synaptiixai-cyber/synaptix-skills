---
name: kinetic-3d-blueprint
version: 1.0.0
description: >
  Builds interactive 3D "how it works" engineering-drawing blueprints for any moving
  machine, mechanism, or physical cycle (seatbelt retractors, engines, pumps, locks,
  gearboxes, clutches, valves, turbines, escapements, biological pumps/hearts).
  Renders crisp ink-outlined toon 3D cutaways on drafting grid paper with translucent
  ghost housings, closed-form kinematics driven by one cycle variable, color-coded
  phases, numbered anti-collision callout balloons, live readouts, analog gauge,
  X-Y cycle loop, draggable scrubber, staged explode, and instant Figure/Sheet view
  switching. Use for "how does X work", "3D mechanism illustration", "animated cutaway",
  "interactive engineering drawing", "show how X locks/pumps/fires/turns".
  NOT for static PBR product renders, architectural buildings, terrain, or 2D charts
  (use interactive-3d-viewer for static/PBR 3D models and synaptix-explainer for 2D cards).
risk: none
env_required: []
tags:
  - 3d
  - mechanism
  - blueprint
  - engineering
  - cutaway
  - kinematics
  - interactive
  - education
author: Synaptix
---

# Kinetic 3D Blueprint
## Interactive Engineering Drawings That Move

A Kinetic 3D Blueprint is a **technical engineering drawing brought to life**: light grey toon-shaded parts with constant-pixel ink outlines on white drafting grid paper, translucent hidden-line ghost casings so the inside is always visible, numbered drafting balloons in two non-overlapping columns, and real closed-form motion driven by **one cycle variable (`state.theta`)** so readers can play, slow down, pause, step phase by phase, scrub a cycle chart, explode casings, and switch between an uncluttered **Figure** card and a full **Sheet** datasheet.

**You write ONLY one compact JavaScript function (`createMechanism`)** containing geometry, closed-form kinematics, phases, callouts, and readouts. **Never write HTML, CSS, DOM listeners, gauges, or charts** — `templates/blueprint.html` builds both layouts and every instrument automatically.

---

## 2-Turn Synaptix Execution Workflow

- **Turn 1 — Load Reference Guides in Parallel (1 roundtrip):**
  Call `load_subskill` on `references/mechanical-patterns.md` and `references/mechanism-api.md` **in parallel in Turn 1** (do not load them sequentially across two turns) to get exact axis rules, ratchet/pawl/valve/slider-crank formulas, and full `kit` helper signatures.
- **Turn 2 — Compile Directly via `scripts/assemble.py`:**
  Call `run_script(script_path="scripts/assemble.py", inputs={"mechanism_js": "...", "summary": "..."})` **directly** in a single call.
  **NEVER call `save_workspace_file` for `.js` files** — `.js` is not a permitted scratchpad extension and calling it wastes an entire turn! Pass the full JavaScript string straight inside `inputs.mechanism_js`.
  `assemble.py` runs JS lexical/brace validation + contract checks and compiles `templates/blueprint.html` into a ready-to-render `html_app`. If `assemble.py` reports any `issues`, fix every issue in one pass and re-run once.

---

## The 7 Non-Negotiable Engineering Rules

1. **One driver variable (`state.theta`).** Every position, angle, lift, flow, and readout comes from `state.theta` (and per-unit `state.phi[i]`). Never use `setTimeout`, `setInterval`, or wall-clock `elapsed` inside `pose()` — otherwise stepping, scrubbing, and slow-motion break. Advance particle streams and state accumulation strictly by `dTheta = theta - lastTheta` (ignoring jumps `> cycle / 2`).
2. **Real mechanical logic, honest phases.** Define **2–4 color-coded phases** using the 4 canonical hues (`HUES.blue`, `HUES.ochre`, `HUES.red`, `HUES.grey`) consistently across 3D parts/fluids, phase panel, X-Y loop, and cycle chart. If phase boundaries depend on state (e.g., check-valve opening pressure or pull-rate lock threshold), compute them dynamically in `bounds(state)` — never fake a static split.
3. **Never hide the action inside opaque shells.** Casings, housings, and shrouds MUST use `kit.ghost(geo)` (dashed hidden-line outline + 3.5% fill) or `kit.M.glass`, toggled via `layers` and optionally wrapped in `kit.explodable(obj, [dx, dy, dz], stage)` so readers can peel shells away while the mechanism keeps running.
4. **Keep rotating vs. stationary groups strictly separated.** Never parent a stationary locking pawl, bracket, or linear webbing strap inside a spinning shaft/spool group! Mount stationary pivots on `root` (or a frame group) and animate only the rotating sub-group.
5. **Respect cylinder & extrude axes explicitly.** Use `kit.xCyl` (axis X), `kit.yCyl` (axis Y), `kit.zCyl` (axis Z), `kit.gearGeometry(..., axis)`, `kit.ratchetGeometry(..., axis)`, `kit.pawlGeometry(...)`, `kit.springGeometry(...)`, `kit.spiralSpringGeometry(...)`, and `kit.roundedBox(...)` instead of guessing manual cylinder rotations.
6. **Drawing palette — no black holes on white paper.** Use `kit.M` (`steel`, `alloy`, `dark`, `valve`, `ceramic`, `rubber`, `copper`, `brass`, `accent`, `glass`) or `kit.toon('#hex')`. Never use colors darker than `#8f98a7` (rubber), never use `transmission:`, and show heat/stress by lerping material color toward red (`#e5482f`) rather than emissive glow. Add `kit.markLine()` on rotating drums/wheels so spin is unmistakable.
7. **Frame full travel & write clear plain English.** Set `view.box` to the bounding box covering **full travel** at both ends of the cycle. Include **6–10 numbered `callouts`** pointing at visible parts (`obj.localToWorld(v.set(...))` for moving parts), **3–5 live `readouts`**, and plain 2–3 sentence phase explanations written for a curious 14-year-old (no em dashes).

---

## Compact Contract & Minimal Template

```js
function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth, rng }) {
  // 1. Named physical dimensions + pure closed-form kinematics of angle `phi`
  const R = 0.8, L = 2.4;
  const slideX = (a) => R * Math.cos(a * D2R) + Math.sqrt(L * L - (R * Math.sin(a * D2R)) ** 2);

  return {
    id: 'slider-crank',
    meta: {
      pageTitle: 'How a Slider-Crank Works',
      fig: 'Fig. 01',
      caption: 'Slider-crank · closed-form rotary-to-linear linkage',
      title: 'How a <em>crank</em> turns spin into push', // one <em> phrase turns red italic
      lede: 'A wheel turns in a circle while the rod converts rotation into straight-line motion.',
      titleBlock: { title: 'Slider-crank', dwg: 'KB-01-001', scale: 'NTS' },
      layout: 'figure', // engine auto-selects figure in chat, sheet in fullscreen; user can toggle live
    },
    cycle: 360,
    start: 25,
    phases: [
      { name: 'Pull back', nick: 'in', list: 'In', short: 'IN', key: 'Moving in', color: HUES.blue,
        text: 'From the far end the crank pin swings over the top and drags the slider block toward the wheel.' },
      { name: 'Push out', nick: 'out', list: 'Out', short: 'OUT', key: 'Moving out', color: HUES.red,
        text: 'Past dead center the pin sweeps underneath and pushes the slider block outward again.' },
    ],
    // bounds: (s) => [0, 180], // optional dynamic phase boundaries
    instances: { count: 1, label: 'Crank', short: 'Crank', offset: [0] },
    driver: {
      inputLabel: 'Drive speed',
      inputHint: 'Controls crank rotation speed.',
      input: 0.35,
      target: (x) => 12 + 108 * x,
      inputFormat: (x) => `${Math.round(12 + 108 * x)} rpm`,
      inertia: 2.0,
      degPerSec: (rpm) => (rpm / 60) * 360,
    },
    speeds: [8, 4, 1],
    speed: 4,
    gauge: { max: 120, red: 100, minor: 5, major: 20, label: 'RPM', unit: 'rpm', value: (s) => s.rate, readout: (v) => Math.round(v) },
    plot: { label: 'Slider travel vs angle', x: (phi) => phi / 360, y: (phi) => slideX(phi) - (L - R), yUnit: 'pos', xTicks: ['0°', 'angle', '360°'], yMin: 1.8 },
    chart: { label: 'Cycle chart', note: 'Drag across the chart to scrub one full turn.', markers: [] },
    layers: [{ key: 'guide', label: 'Guide', on: true }],
    // actions: [{ label: 'Test Mode', active: (s) => ..., run(s, api) { ... } }],
    view: {
      target: [1.4, 0, 0.2], dir: [1.2, 1.5, 5],
      radius: 2.75, radiusFigure: 2.9, radiusCompact: 3.3, minDist: 4, maxDist: 28,
      box: [[-1.2, -1.2, -0.6], [4.2, 1.2, 0.6]],
    },
    compactCallouts: [1, 2, 3],

    build(kit, api) {
      const { part, ghost, explodable, zCyl, markLine, M, scene } = kit;
      const root = new THREE.Group();
      scene.add(root);

      const wheel = new THREE.Group();
      wheel.add(part(zCyl(R + 0.18, 0.16, 40), M.steel));
      const pin = part(zCyl(0.1, 0.48, 20), M.steel); pin.position.set(R, 0, 0.2); wheel.add(pin);
      const mark = markLine(0.32, 0.08); mark.rotation.z = -Math.PI / 2; mark.position.z = 0.1; wheel.add(mark);
      root.add(wheel);

      const rod = new THREE.Group();
      rod.add(part(new THREE.BoxGeometry(L, 0.14, 0.1).translate(L / 2, 0, 0), M.steel));
      rod.position.z = 0.4;
      root.add(rod);

      const block = part(new THREE.BoxGeometry(0.7, 0.5, 0.6), M.alloy);
      root.add(block);

      const guide = ghost(new THREE.BoxGeometry(2.7, 0.7, 0.8));
      guide.position.set(2.4, 0, 0.4);
      root.add(explodable(guide, [0, 1.1, 0], 0));

      function pose(theta, dt, state) {
        const a = theta * D2R;
        wheel.rotation.z = a;
        const px = R * Math.cos(a), py = R * Math.sin(a), sx = slideX(theta);
        rod.position.set(px, py, 0.4);
        rod.rotation.z = Math.atan2(-py, sx - px);
        block.position.set(sx, 0, 0.4);
      }

      return {
        root, pose,
        setLayer(k, on) { if (k === 'guide') guide.visible = on; },
        callouts: [
          { n: 1, name: 'Crank wheel', at: (v) => v.set(-0.6, -0.7, 0.1) },
          { n: 2, name: 'Connecting rod', at: (v) => rod.localToWorld(v.set(L * 0.5, 0, 0)) },
          { n: 3, name: 'Slider block', at: (v) => block.localToWorld(v.set(0, 0.25, 0)) },
          { n: 4, name: 'Guide rail', at: (v) => guide.localToWorld(v.set(1.2, 0.35, 0.4)) },
        ],
        readouts: [
          { label: 'Crank angle', value: ({ phi }) => `${Math.round(phi)}°` },
          { label: 'Travel', value: ({ phi }) => `${(slideX(phi) - (L - R)).toFixed(2)} u` },
          { label: 'Motion', value: ({ phi }) => (mod(phi, 360) < 180 ? 'returning' : { text: 'pushing', cls: 'on' }) },
        ],
      };
    },
  };
}
```

---

## `scripts/assemble.py` Input Contract

- `mechanism_js` *(required)*: Complete JS string defining `createMechanism(...)` (no `import` statements, no `<script>` tags, no external URLs, no `setTimeout`/`setInterval`, no `transmission:`).
- `summary` *(required)*: Concise plain-text summary describing what the blueprint demonstrates and which controls/modes the user can explore.
- `title` *(optional)*: Page title override (auto-extracted from `meta.pageTitle` if omitted).
- `default_layout` *(optional)*: `"auto"` (default: `figure` in inline chat, `sheet` in wide fullscreen) | `"figure"` | `"sheet"`.
- `export_filename` *(optional)*: PNG filename for the snapshot button.

**Pre-compile self-check:** Verify every `new THREE.Group()` sub-assembly (such as sensor/valve/clutch groups) is attached to `root` (or a parent attached to `root`) via `.add(...)`, and return just the formatted number from `gauge.readout` (since `gauge.unit` renders the unit label).
