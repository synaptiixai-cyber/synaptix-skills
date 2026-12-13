# Domain Subskill — Mechanical, Aerospace, Automotive & Robotics

> **Routing Check:** If the user specifically asks *"how does this mechanism work"* for a cyclic moving machine (seatbelt retractor, pump, piston engine, escapement, clutch, valve), prefer **`kinetic-3d-blueprint`** for an ink-outlined cutaway engineering drawing with phases and live instruments. Use **`interactive-3d-viewer`** when the user wants a PBR-rendered hardware studio, product teardown, or turbine/robot showcase.

## Studio Defaults
- `theme`: `"obsidian"`
- `ground_model`: `false` (floating engineering cutaway) or `true` (on a calibration stand/baseplate)
- `show_grid`: `true`

## Geometry Craftsmanship
1. **Profiled Rotational Housings (`studio.geo.lathe` + `shell: true`):**
   - Explicitly model outer shell, lip bevel/radius, mounting flanges, and inner cavity wall in the 2D `[radius, axialCoord]` profile so the housing has real wall thickness when sliced by the Cross-Section plane.
   - Tag every outer nacelle, casing, and cover with **`shell: true, stage: 0`** in `studio.registerPart(...)` so **X-Ray Shell**, **Shells-only Cross-Section Slice**, and **Staged Explode** automatically peel away the housing while keeping internal rotors, gears, and shafts solid and intact!
   - **Shared Local Axis Rule:** `LatheGeometry` and `CylinderGeometry` BOTH default to the **local Y-axis** in Three.js. Prefer `studio.geo.xCyl` / `yCyl` / `zCyl` for axis-explicit shafts and drums, or keep all concentric lathe housings, shafts, compressor hubs, combustors, nozzles, and radial blade rings aligned along local Y and apply a single rotation on the parent root group (e.g. `rotation.z = -Math.PI / 2` to orient the centerline along world X). Never rotate an inner hub 90° relative to its housing.
   - Use `side: THREE.DoubleSide` only on thin open shrouds or cutaway sections; prefer closed solid profiles.
2. **Stage-Differentiated Radial Machinery (`studio.geo.instancer` & `studio.geo`):**
   - Never clone one identical rotor across all stages. Differentiate chord width, pitch angle, blade count, and hub-to-tip ratio between stages (e.g. wide swept fan blades vs dense short high-pressure compressor blades vs shrouded turbine blades).
   - Use `studio.geo.gearGeometry`, `ratchetGeometry`, `pawlGeometry`, `springGeometry`, `spiralSpringGeometry`, and `studio.geo.instancer(geo, mat, count)` for bolts, blades, vanes, and fasteners around pitch circles.
   - Add bolting flanges, shafts, bearings, and fuel manifolds (`studio.geo.sweep([[x,y,z], ...], r)`).
3. **Multi-Spool Deterministic Animation:**
   - Group concentric rotating shafts separately (`lpSpool`, `hpSpool`) and drive them in `studio.onUpdate((dt) => ...)` using realistic speed ratios and a live RPM slider.
   - Optional streamline flow particles (`THREE.Points` with cool intake blue → compressed slate → amber combustor → hot exhaust orange vertex colors, updating positions in-place with zero per-frame allocations).
4. **Staged Axial + Radial Exploded Assembly (`stage: 0 / 1 / 2`):**
   - Tag outer cowlings/housings `shell: true, stage: 0` moving radially outward (`new THREE.Vector3(0, 2.2, 0)`).
   - Tag mid sub-assemblies `stage: 1` separating along the primary drive axis (`-2.4`, `+2.4`).
   - Tag inner core assemblies `stage: 2` separating subtly (`-1.1`, `+1.1`) so the user sees layers peel open cleanly without flying off-screen.

## Recommended Domain Controls (3–5)
- **Rotor RPM / Drive Speed** slider (`0–100%`)
- **Thermal / Cutaway Mode** selector (Machined PBR / Thermal Gradient / Internal Core Focus)
- **Airflow / Fluid Streamlines** toggle or slider
- **Outer Casing Opacity** slider (`0–100%`) wired directly to `studio.setShellXray(val / 100)` or `studio.setPartOpacity('housing', val / 100)`
