# Kinetic 3D Blueprint — Mechanism & Kit API Reference

## 1. `createMechanism(helpers)` Signature

Your `mechanism_js` defines:

```js
function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth, rng }) {
  return { /* mechanism spec */ };
}
```

- `THREE`: Three.js r169 namespace.
- `HUES`: `{ blue: '#2f7de1', ochre: '#d98e04', red: '#e5482f', grey: '#7b8494' }`.
- `D2R`: `Math.PI / 180`.
- `mod(a, n)`: Always-positive modulo `((a % n) + n) % n`.
- `clamp01(x)`: Clamps `x` to `[0, 1]`.
- `smooth(a, b, x)`: Cubic smoothstep from `a` to `b`.
- `rng(seed)`: Deterministic PRNG returning `[0, 1)`.

---

## 2. Mechanism Object Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Short slug (e.g. `'seatbelt-retractor'`, `'four-stroke'`). |
| `meta` | yes | `{ pageTitle, fig, caption, title, lede, titleBlock: { title, dwg, scale? }, layout? }`. Wrap one key phrase in `meta.title` with `<em>...</em>` for the red italic accent. |
| `cycle` | yes | Driver degrees per full cycle (`360` for most machines; `720` for 4-stroke engines). |
| `start` | no | Initial `state.theta` (choose a legible mid-action angle, e.g. `25`). |
| `phases` | yes | Array of 2–4 objects: `{ name, nick, list, short, key, color, text }`. `nick` is a 1-word nickname; `text` is 2–3 clear sentences explaining what moves and why. |
| `bounds(state)` | no | Returns array of phase start angles (length = `phases.length`). Omit for equal slices. May depend on `state.mech` or `state.input`; a 0-width phase is automatically skipped in chart/step logic. |
| `instances` | yes | `{ count, label, short, offset[] }`. For single-unit mechanisms: `{ count: 1, label: 'Retractor', short: 'Unit', offset: [0] }`. For multi-unit (e.g. 4 cylinders): `{ count: 4, label: 'Cylinder', short: 'Cyl', offset: [0, 540, 180, 360] }`. |
| `driver` | yes | `{ inputLabel, inputHint?, input (0..1), start?, target(x), inputFormat?(x), inertia?, degPerSec(rate) }`. Each frame `state.rate` eases toward `target(state.input)` and `state.theta += degPerSec(state.rate) / state.slow * dt`. |
| `speeds`, `speed` | yes | Slow-motion divisors (e.g. `[8, 4, 1]` or `[60, 12, 1]`; `1` displays as `1x`) and default `speed`. |
| `gauge` | no | Sheet analog dial: `{ max, red?, minor, major, tick?(v), label, unit, value(state), readout?(v) }`. |
| `plot` | no | Sheet live X-Y loop: `{ label, x(phi, state) -> 0..1, y(phi, state), yUnit, xTicks: [left, mid, right], yMin }`. |
| `chart` | no | `{ label, note?, markers?: [{ at: number | (state) => number, kind: 'spark' | 'tick' }] }`. |
| `layers` | no | Mechanism visibility toggles: `[{ key, label, on }]` (Labels and Orbit are added automatically). |
| `actions` | no | Extra mode/trigger buttons: `[{ label, active?(state) -> bool, run(state, api) }]`. Great for switching fault/test modes (e.g. `Normal Pull` / `Sudden Jerk` / `Vehicle Tilt`) or releasing pressure. |
| `view` | yes | `{ target: [x,y,z], dir: [x,y,z], radius, radiusFigure?, radiusCompact?, minDist?, maxDist?, box: [[x0,y0,z0], [x1,y1,z1]] }`. `box` MUST enclose full motion travel so callout columns stay clear of moving parts. |
| `compactCallouts` | no | Array of callout `n` numbers to keep on narrow phones (e.g. `[1, 2, 4, 6]`). |
| `build(kit, api)` | yes | Builds the 3D scene once and returns `{ root, pose, callouts, readouts, setLayer?, tagAnchor?, focusChanged? }`. |

---

## 3. `kit` Helpers Inside `build(kit, api)`

| Helper | Purpose |
| --- | --- |
| `kit.THREE`, `scene`, `camera`, `controls`, `renderer` | Live Three.js r169 scene objects. |
| `kit.M` | Shared drawing-grade toon materials: `steel`, `alloy`, `dark`, `valve`, `ceramic`, `rubber`, `copper`, `brass`, `accent`, `glass`. |
| `kit.toon(hex, extra)` | Create a custom 3-step toon material (clone per animated part if you lerp its `.color`!). |
| `kit.part(geo, mat, { edges: 30, outline: true })` | Solid part: toon mesh + ink feature edges + constant-pixel silhouette outline. |
| `kit.ghost(geo, threshold = 30)` | Hidden-line casing: faint 3.5% tint + dashed ink outline. Use for outer housings. |
| `kit.ghostRings(curve, r, count = 5)` | Dashed circular ribs along a translucent `TubeGeometry` curve. |
| `kit.explodable(obj, [dx, dy, dz], stage = 0)` | Wraps `obj` in a staged-explode carrier group and auto-enables the toolbar **Explode** button. Stage `0` = outer covers (move first), `1` = mid plates, `2` = core sub-assemblies. `pose()` animates `obj` locally without colliding with the explode offset! |
| `kit.xCyl(r, len, seg, open)` / `kit.yCyl(...)` / `kit.zCyl(...)` | Cylinders aligned along X, Y, or Z axes (eliminates rotation confusion). |
| `kit.roundedBox(w, h, d, r, seg)` | Chamfered/rounded enclosure or bracket (no external addon needed). |
| `kit.gearGeometry(r, teeth, depth, hole, toothH, axis)` | Spur gear extruded along `'x'`, `'y'`, or `'z'` (default `'x'`). |
| `kit.ratchetGeometry(r, teeth, depth, hole, toothH, axis, dir)` | Asymmetric sawtooth ratchet wheel (steep lock face + sloped ramp; default `axis = 'z'`). |
| `kit.pawlGeometry(len, width, hookDepth, depth)` | Pivoted locking pawl with pivot hole at local `(0, 0, 0)` and tooth hook at `+X`. |
| `kit.springGeometry(r, turns, wire)` | Helical coil spring of unit height along `+Y` (compress via `mesh.scale.y`). |
| `kit.spiralSpringGeometry(innerR, outerR, turns, wire)` | Flat Archimedean torsion spiral in XY plane (clockwork / seatbelt retractor spring). |
| `kit.lathe([[r, y], ...], seg)` | Rotational profile turned around Y. |
| `kit.sweep(profile, path, { closed, y })` | Mitred 2D `[outward, height]` profile swept along XZ polyline. |
| `kit.hull(pts)` / `kit.arc(cx, cz, r, a0, a1, n)` | 2D convex hull (belts/chains) and XZ circular arcs. |
| `kit.markLine(len, r0, color)` | Red timing mark showing rotation clearly on drums/wheels/shafts. |
| `kit.inkRing(r, y)` / `kit.inkRingZ(r, z)` | Crisp ink circles in XZ or XY planes. |
| `kit.stream(points, color, { count, size, parent })` | Particle flow along a `CatmullRomCurve3`. Call `.advance(dFraction)` tied to `dTheta`, fade via `.mat.opacity`. |
| `kit.flash(size)` | Normal-blended radial spark/impact burst sprite (visible on white paper). |

---

## 4. `api`, `state`, and Returned Model

- `api`: `{ state, phaseOf(phi), phiOf(i), bounds(), cycle }`.
- `state`: `{ theta, phi[], playing, input, rate, slow, focus, explode, layers, mech }`. Store mechanism-specific flags/accumulators in `state.mech` (e.g. `state.mech.mode = 'jerk'`, `state.mech.pressure = 1.0`).
- Returned model from `build(kit, api)`:
  - `root`: Top-level `THREE.Group`.
  - `pose(theta, dt, state)`: Pure deterministic pose update from `theta` and `state`.
  - `callouts`: `[{ n: 1, name: 'Part Name', at(v, state) { ... } }, ...]`. Use `partObj.localToWorld(v.set(lx, ly, lz))` for any moving or explodable part!
  - `readouts`: `[{ label: 'Label', value({ phi, i, s, phase, api }) { return 'text' | { text, cls: 'on' | 'hot' }; } }]`.
  - `setLayer(key, on)`: Toggle visibility of mechanism layers.
  - `tagAnchor(i, v, where)`: Required only when `instances.count > 1` (`where` is `'above'`, `'point'`, or `'below'`).
