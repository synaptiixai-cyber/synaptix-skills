# Mechanical Patterns, Kinematics & Hard-Won Design Rules

Use these proven patterns whenever designing a kinetic 3D blueprint from a brief user prompt.

---

## 1. Archetype Recipes (Pick the Closest Mechanical Family)

### Pattern A — Locking / Ratchet / Clutch / Inertial Mechanisms
*(Seatbelt retractors, ratcheting wrenches, freewheels, torque limiters, centrifugal clutches, pin-tumbler locks)*

- **Coordinate system (critical!):** Align the main spool/ratchet/clutch shaft along **world Z** (`kit.zCyl`, `kit.ratchetGeometry(..., 'z')`, `kit.spiralSpringGeometry(...)` in XY plane) so the front-three-quarter camera (`dir: [2.2, 1.4, 5.2]`) looks directly into the ratchet teeth, centrifugal flyweights, locking pawl, and pendulum!
- **Group separation rule (never break this!):**
  - `frameGrp` (stationary): mounting bracket, sensor cup, **locking pawl pivot**, guide slot.
  - `spoolGrp` (rotates around Z): spool core, left/right flanges, wound webbing drum (uniform cylinder, NEVER a tapered cone!), ratchet wheel, centrifugal clutch disc, timing `markLine`.
  - `webbingTail` (linearly translates/scales along Y, mounted on `frameGrp`, NEVER inside `spoolGrp`!): a flat strap exiting tangentially from the spool drum edge (`x = -spoolR` or `+spoolR`) going vertically upward through a stationary guide slot, with subtle horizontal weave/chevron marks that slide upward when the spool rotates!
  - `casingGrp` (wrapped in `kit.explodable(..., [0, 0, 1.4], 0)`): translucent `kit.ghost()` / `M.glass` protective cover so every internal tooth and pawl stays visible on frame 0.
- **How to model a dual-trigger cycle cleanly from ONE `theta` (e.g. Seatbelt Retractor `cycle = 360`):**
  - `state.mech.mode`: `'jerk'` (Webbing-Sensitive Centrifugal Clutch) vs `'tilt'` (Vehicle-Sensitive Inertial Pendulum) vs `'normal'` (Gentle Unwind & Retract), switched via `actions` buttons with `active: (s) => s.mech.mode === '...'` AND driven by the slider (`Pull acceleration / Vehicle G`).
  - Phase 1 (`0°–150°`, `HUES.blue`, **"Free Pull"**): Spool rotates smoothly, webbing marks travel upward, torsion spiral winds slightly, centrifugal flyweights stay tucked against return springs, pendulum ball sits centered in its cup, locking pawl sits clear outside `outerR + 0.12`.
  - Phase 2 (`150°–230°`, `HUES.ochre`, **"Trigger"**):
    - In `'jerk'` mode (or high slider): spool accelerates rapidly; centrifugal flyweight arms pivot outward against return springs to catch the sensor cam ring, which cams the locking pawl inward toward the ratchet teeth.
    - In `'tilt'` mode: vehicle/sensor chassis tilts (or inertial pendulum ball rolls up the conical cup wall), lifting the sensor lever straight up into the pawl linkage.
    - In `'normal'` mode: smooth deceleration and spring retraction with zero pawl engagement.
  - Phase 3 (`230°–360°`, `HUES.red`, **"Locked"**): In `'jerk'`/`'tilt'` modes, the pawl hook seats cleanly into a ratchet tooth valley (compute exact engagement angle from `outerR` and pivot distance!), spool rotation halts (`spoolAngle` freezes on lock!), pawl & active sensor tint toward red (`lerp`), impact `flash()` pulses at the tooth contact point, and tension spikes on the live gauge & X-Y plot!
- **Exact Pawl-to-Ratchet Geometry Rule:**
  - Place pawl pivot at `(px, py)` at distance `d = Math.hypot(px, py) > ratchetOuterR + 0.35`.
  - Use `kit.pawlGeometry(len, width, hookDepth, depth)` where `len ≈ d - ratchetInnerR - 0.08`, oriented so at rest (`rot = restAngle`) the hook tip clears `ratchetOuterR + 0.14`, and at lock (`rot = lockAngle`) the hook tip lands squarely in the tooth root radius `rIn + 0.03` without piercing the hub!

### Pattern B — Reciprocating / Rotary-to-Linear Linkages
*(4-stroke/2-stroke engines, compressors, slider-cranks, scotch yokes, piston pumps, sewing machines)*

- Exact slider-crank formula:
  `y(a) = R * Math.cos(a) + Math.sqrt(L * L - (R * Math.sin(a)) ** 2)` (with `L >= 2.2 * R`).
- Connecting rod angle from crankpin `(px, py)` to wrist pin `(0, y)`: `Math.atan2(px, y - py)`.
- Valve springs: anchor the spring's base to the stationary cylinder head and compress along Y (`scale.y = restH - lift`).
- Multi-cylinder machines: set `instances: { count: 4, label: 'Cylinder', short: 'Cyl', offset: [0, 540, 180, 360] }` and pose unit `i` strictly from `state.phi[i]`. Provide `tagAnchor(i, v, where)` for clickable cylinder tags.
- Fluid / gas inside chamber: a `MeshBasicMaterial({ transparent: true, opacity: 0.25, depthWrite: false })` cylinder whose `scale.y` tracks piston clearance height and whose `.color` shifts smoothly across `HUES.blue` (intake) → `HUES.ochre` (compression) → `HUES.red` (power) → `HUES.grey` (exhaust).

### Pattern C — Fluid / Pressure / Valve Cycles
*(Bike pumps, check valves, hydraulic rams, heart chambers/valves, peristaltic pumps, turbofans)*

- Use `kit.M.glass` + `kit.ghostRings(curve, r, n)` for translucent barrels, pipes, chambers, and hoses so the piston, check-valve ball/flaps, and fluid flow stay 100% legible.
- Use `kit.stream(points, color, { count, size, parent })` for fluid flow. Advance strictly by `dTheta = theta - lastTheta`:
  ```js
  const dTheta = theta - lastTheta;
  lastTheta = theta;
  if (dTheta > 0 && dTheta < cycle * 0.5) flow.advance(dTheta / 120);
  ```
- Dynamic phase boundaries (`bounds(state)`): when delivery/opening depends on accumulated pressure or resistance (stored in `state.mech`), compute the exact threshold angle in `bounds(state)` every frame so the cycle chart, phase panel, and step buttons stay 100% physically honest.

### Pattern D — Gear Trains / Cams / Escapements / Clocks
*(Planetary gearsets, differentials, Swiss lever escapements, Geneva drives, cam-followers)*

- Meshing spur gears of pitch radii `r1`, `r2` (tooth counts `z1`, `z2`): center distance = `r1 + r2 - toothH`, rotation ratio `angle2 = -angle1 * (z1 / z2) + phaseOffset` where `phaseOffset = Math.PI / z2` aligns tooth-to-valley mesh accurately!
- Always place a `kit.markLine()` on input and output gears so the gear ratio and direction reversal are immediately visible at a glance.

---

## 2. Hard-Won Pitfalls (Avoid Every One of These)

1. **Never share a material across parts if you mutate `.color` in `pose()`.** Clone it (`M.steel.clone()` or `kit.toon('#c3ccd8')`) for any part that heats up or highlights red on lock/load; mutating `kit.M.steel` turns every steel part in the scene red!
2. **Never use dark materials on white paper.** Anything darker than rubber (`#8f98a7`) turns into an unreadable black blob against `#f8f9fb`. Keep belts/webbing/tires in `#8f98a7`–`#a4afbe` with crisp ink edges.
3. **Always compute `view.box` at FULL travel.** Include handles at top of stroke, extended webbing/pistons, and exploded covers so two-column callouts sit cleanly outside the silhouette at every angle.
4. **Callout anchors for moving/explodable parts MUST use `localToWorld`.** Write `at: (v) => myPart.localToWorld(v.set(lx, ly, lz))` instead of hardcoded world coordinates — then leaders track both animation and explode smoothly.
5. **Never leave the mechanism frozen at `theta = 0` on load.** Choose `start` (e.g. `25°`) and `driver.input` (e.g. `0.35–0.5`) so the blueprint is gently running and visibly teaching the moment it opens.
6. **Keep 6–10 callouts, short names (2–3 words max), and `compactCallouts` (4–5 key numbers)** so phone viewports stay uncluttered.
7. **Copy quality:** Plain words for a curious 14-year-old. Each phase's `text` answers: *what moves, what it does to the load/fluid/lock, and why it matters*. Never use em dashes (`—`).
