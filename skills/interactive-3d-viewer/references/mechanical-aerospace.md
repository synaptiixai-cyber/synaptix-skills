# Domain Subskill — Mechanical, Aerospace, Automotive & Robotics

## Studio Defaults
- `theme`: `"obsidian"`
- `ground_model`: `false` (floating engineering cutaway) or `true` (on a calibration stand/baseplate)
- `show_grid`: `true`

## Geometry Craftsmanship
1. **Profiled Rotational Housings (`LatheGeometry`):**
   - Explicitly model outer shell, lip bevel/radius, mounting flanges, and inner cavity wall in the 2D `Vector2(radius, axialCoord)` profile so the housing has real wall thickness when sliced by the Cross-Section plane.
   - **Shared Local Axis Rule:** `LatheGeometry` and `CylinderGeometry` BOTH default to the **local Y-axis** in Three.js. Keep all concentric housings, shafts, compressor hubs, combustors, nozzles, and radial blade rings aligned along local Y, and apply a single rotation on the parent root group (e.g. `rotation.z = -Math.PI / 2` to orient the engine centerline along world X) — never add `rotation.x = Math.PI / 2` to inner `CylinderGeometry` hubs/casings inside an already-rotated assembly, or they will stick out perpendicular to the housing.
   - Use `side: THREE.DoubleSide` only on thin open shrouds or cutaway sections; prefer closed solid profiles.
2. **Stage-Differentiated Radial Machinery (`InstancedMesh`):**
   - Never clone one identical rotor across all stages. Differentiate chord width, pitch angle, blade count, and hub-to-tip ratio between stages (e.g. wide swept fan blades vs dense short high-pressure compressor blades vs shrouded turbine blades).
   - Build a single beveled airfoil or tooth via `ExtrudeGeometry` and instance radially around a machined titanium spinner/hub (`LatheGeometry`) using pre-allocated `THREE.Object3D` dummy transforms.
   - Add bolting flanges (`InstancedMesh` hex bolts around flange pitch circles), shafts, bearings, fuel manifolds (`TubeGeometry` along `CatmullRomCurve3`), and stator vanes.
3. **Multi-Spool Deterministic Animation:**
   - Group concentric rotating shafts separately (`lpSpool`, `hpSpool`) and drive them in `studio.onUpdate((dt) => ...)` using realistic speed ratios and a live RPM slider.
   - Optional streamline flow particles (`THREE.Points` with cool intake blue → compressed slate → amber combustor → hot exhaust orange vertex colors, updating positions in-place with zero per-frame allocations).
4. **Axial + Radial Exploded Assembly:**
   - Separate inline stages along the primary drive axis (`-2.6`, `-1.3`, `0`, `+1.3`, `+2.6`) while lifting upper cowlings/nacelles radially (`new THREE.Vector3(0, 2.1, 0)`) so internal mechanisms remain legible and unobstructed.

## Recommended Domain Controls (3–5)
- **Rotor RPM / Drive Speed** slider (`0–100%`)
- **Thermal / Cutaway Mode** selector (Machined PBR / Thermal Gradient / Internal Core Focus)
- **Airflow / Fluid Streamlines** toggle or slider
- **Nacelle / Outer Casing Opacity** slider (`0–100%`) for X-ray inspection without slicing
