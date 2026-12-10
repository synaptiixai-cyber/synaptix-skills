# Domain Subskill — Molecular, Biological, Anatomical & STEM Visualization

## Studio Defaults
- `theme`: `"scientific"` (molecules, DNA, orbitals, physics) or `"archival"` (anatomical/botanical exhibits)
- `ground_model`: `false`
- `show_floor_plinth`: `false`
- `show_grid`: `false` (unless a coordinate reference plane aids comprehension)
- `auto_rotate`: `true` (gentle turntable optional)

## Geometry Craftsmanship
1. **Parametric Helices & Curved Backbones:**
   - Compute exact 3D helical coordinates (`radius`, `pitch`, `basePairsPerTurn`, phase offset for major/minor grooves — e.g., B-DNA ~`10.5` bp/turn with `~140°` strand offset creating genuine major and minor grooves!).
   - Build backbones with `CatmullRomCurve3` + `TubeGeometry`, and orient cylindrical bonds/rungs cleanly between exact endpoints using `quaternion.setFromUnitVectors(UP, dir.normalize())`.
2. **Distinguish Scientific Representation Modes:**
   - **Ball-and-Stick:** scaled covalent radii + explicit single/double/hydrogen bond cylinders (use dashed small spheres/segments for H-bonds).
   - **Space-Filling (CPK / van der Waals):** scale instanced atom matrices smoothly to van der Waals radii without reconstructing geometry!
   - **Backbone / Schematic:** highlight structural ribbon/tube while dimming side chains.
3. **Restrained Scientific Color Coding:**
   - Follow standard CPK/biochemistry conventions (Carbon `#334155`, Nitrogen `#38bdf8`, Oxygen `#f43f5e`, Phosphorus `#f59e0b`, Sulfur `#eab308`, Hydrogen `#e2e8f0`; distinct paired nucleotide hues for A–T vs G–C).
   - Never fabricate measured coordinates as experimental PDB data — state clearly in specs when a structure is an idealized parametric model (e.g., `"Model": "Parametric B-DNA (10.5 bp/turn)"`).
4. **Clean Dynamic Rebuilds:**
   - When an Unwind/Twist or Conformation slider alters backbone topology, call `studio.disposeGroup(...)` before rebuilding, or pre-allocate `InstancedMesh` buffers and update matrices in-place for allocation-free 60fps interaction.

## Recommended Domain Controls (3–5)
- **Representation Mode** selector (`Ball & Stick` / `Space-Filling (VDW)` / `Backbone Schematic`)
- **Conformation / Unwind / Twist** slider
- **Bond / Hydrogen-Bond / Electron Cloud** visibility toggle
- **Thermal / Orbital Animation Speed** slider (`0–100%`)
