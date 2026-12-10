# Domain Subskill — Consumer Products, Electronics, Optics & Industrial Design

## Studio Defaults
- `theme`: `"archival"` (museum/industrial studio) or `"obsidian"` (dark precision hardware)
- `ground_model`: `true`
- `show_floor_plinth`: `true`
- `show_grid`: `false` (or subtle plinth)

## Geometry Craftsmanship
1. **Enclosure Precision & Surface Transitions:**
   - Use `RoundedBoxGeometry`, beveled `ExtrudeGeometry`, and `LatheGeometry` (lens barrels, dials, knobs, speaker cones) to build authentic chamfered enclosures with real parting lines, recessed ports, vents (`InstancedMesh` slots), and tactile knurled rings (`InstancedMesh` ribs).
   - Separate outer shell halves (`Top Enclosure`, `Bottom Chassis`) from internal engineering (`Main PCB & SoC`, `Battery Cell Pack`, `Optical / Acoustic Module`, `Thermal Vapor Chamber / Heatsink`) so Explode View and **Isolate** reveal plausible manufacturing layout!
2. **Internal PCB & Precision Detail:**
   - Give PCBs matte soldermask (`#0f3d2e` or `#161b26`, `roughness: 0.55`), metallic SMD shields (`metalness: 0.85, roughness: 0.28`), copper heatpipes (`TubeGeometry`, `#c87544`), and instanced connectors/capacitors.
3. **Material Restraint:**
   - Pair bead-blasted anodized aluminum (`metalness: 0.84, roughness: 0.34`), soft-touch elastomer (`metalness: 0.0, roughness: 0.88`), coated optical glass (`MeshPhysicalMaterial`, `clearcoat: 1.0`, low roughness, subtle blue/emerald AR tint), and carbon fiber (`studio.textures.carbonFiber()`).
4. **Controlled Product-Studio Explode:**
   - Stack exploded layers cleanly along the primary assembly axis (usually vertical Y for laptops/phones/watches or axial Z for cameras/lenses) with balanced spacing so every internal sub-assembly is immediately readable.

## Recommended Domain Controls (3–5)
- **Chassis Finish / Material Swatch** selector (Anodized Titanium / Matte Obsidian / Ceramic Sand / Carbon)
- **Outer Shell Transparency (X-Ray)** slider (`0–100%`)
- **Articulation / Mechanical Action** slider (e.g., lens focus extension, hinge angle, dial rotation)
- **Internal Thermal / Signal Path** highlight toggle
