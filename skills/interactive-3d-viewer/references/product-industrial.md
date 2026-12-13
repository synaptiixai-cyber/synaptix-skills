# Domain Subskill — Consumer Products, Electronics, Optics & Industrial Design

## Studio Defaults
- `theme`: `"archival"` (museum/industrial studio) or `"obsidian"` (dark precision hardware)
- `ground_model`: `true`
- `show_floor_plinth`: `true`
- `show_grid`: `false` (or subtle plinth)

## Geometry Craftsmanship
1. **Enclosure Precision & Surface Transitions:**
   - Use `RoundedBoxGeometry`, beveled `ExtrudeGeometry`, and `LatheGeometry` (lens barrels, dials, knobs, speaker cones) to build authentic chamfered enclosures with real parting lines, recessed ports, vents (`InstancedMesh` slots), and tactile knurled rings (`InstancedMesh` ribs).
   - Separate outer shell halves (`Top Enclosure`, `Bottom Chassis` — tagged **`shell: true, stage: 0`**) from mid-layers (`stage: 1`) and internal engineering (`Main PCB & SoC`, `Battery Cell Pack`, `Optical / Acoustic Module`, `Thermal Vapor Chamber / Heatsink` — `stage: 2`) so Staged Explode, **X-Ray Shell**, Shell-Only Cross-Section Slice, and **Isolate** reveal plausible manufacturing layout!
2. **Internal PCB & Precision Detail:**
   - Give PCBs matte soldermask (`#0f3d2e` or `#161b26`, `roughness: 0.55`), metallic SMD shields (`metalness: 0.85, roughness: 0.28`), copper heatpipes (`studio.geo.sweep`, `#c87544`), and instanced connectors/capacitors (`studio.geo.instancer`).
3. **Material Restraint:**
   - Pair bead-blasted anodized aluminum (`metalness: 0.84, roughness: 0.34`), soft-touch elastomer (`metalness: 0.0, roughness: 0.88`), coated optical glass (`MeshPhysicalMaterial`, `transparent: true, opacity: 0.32, clearcoat: 1.0`, never `transmission:`), and carbon fiber (`studio.textures.carbonFiber()`).
4. **Controlled Product-Studio Explode:**
   - Stack exploded layers cleanly along the primary assembly axis (usually vertical Y for laptops/phones/watches or axial Z for cameras/lenses) using `stage: 0 / 1 / 2` so outer shells peel off before inner modules separate.

## Recommended Domain Controls (3–5)
- **Chassis Finish / Material Swatch** selector (Anodized Titanium / Matte Obsidian / Ceramic Sand / Carbon)
- **Outer Shell Transparency (X-Ray)** slider (`0–100%`) wired directly to `studio.setShellXray(val / 100)`
- **Articulation / Mechanical Action** slider (e.g., lens focus extension, hinge angle, dial rotation)
- **Internal Thermal / Signal Path** highlight toggle
