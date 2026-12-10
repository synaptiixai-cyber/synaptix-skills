# Domain Subskill — Architecture, Interiors, Urban Massing & Solar Studies

## Studio Defaults
- `theme`: `"daylight"` (active solar shadows) or `"archival"` (museum exhibition model)
- `ground_model`: `true`
- `show_floor_plinth`: `true`
- `show_grid`: `true`

## Geometry Craftsmanship
1. **Site, Topography & Plinth:**
   - Build contoured stepped terrain terraces using stacked beveled `ExtrudeGeometry` slabs with matte limestone/concrete texture (`studio.textures.concrete('#dcd6ca')`, `roughness: 0.9`). Never drop a building onto a flat neon-green square.
   - Establish dimensional consistency (e.g. `1 scene unit = 2m` or `1m`, floor-to-floor `3.2–3.8m`, slab thickness `0.35m`, mullion spacing `1.5m`).
2. **Layered Architectural Assemblies (Register Each Level Separately):**
   - Decompose into `Site & Courtyard`, `Foundation / Ground Floor`, `Upper Level(s)`, `Glazing & Facade Louvers`, `Roof Canopy / Pergola`, and `Landscape & Water`.
   - Assign upward vertical `explodeVec` values (`(0, 0, 0)`, `(0, 1.0, 0)`, `(0, 2.2, 0)`, `(0, 3.4, 0)`) so Explode View creates a classic architectural axonometric floor-by-floor diagram!
3. **Depth Over Box-Building:**
   - Recess glass panes behind structural slab edges and columns (`MeshPhysicalMaterial` with `transparent: true, opacity: 0.34, roughness: 0.06, clearcoat: 1.0`).
   - Instance repetitive mullions, timber brise-soleil louvers (`studio.textures.wood`), balconies, and structural columns via `InstancedMesh`.
   - Model interior courtyard features: recessed reflecting pool (`color: 0x3b8296, roughness: 0.06, clearcoat: 1.0`), exterior steps, cantilevers, and restrained minimalist trees (tapered trunks + layered muted-olive canopies).
4. **Calibrated Solar Study (`studio.setSunPosition(hour)`):**
   - Call `studio.setSunPosition(initialHour)` inside `buildScene(studio)` so sun azimuth, elevation, color warmth, and shadow lengths start calibrated and update seamlessly as the user drags the Time-of-Day slider (`06:30–19:30`).

## Recommended Domain Controls (3–5)
- **Time of Day (Solar Angle)** slider (`6.5` to `19.5`, formatted as `HH:MM`) calling `studio.setSunPosition(hour)`
- **Glazing / Facade Opacity** slider (`10–100%`) to peer into interior floor plans
- **Roof / Upper Floor Cutaway** selector (Full Massing / Interior Plan View / Structural Frame)
- **Site Context / Trees** toggle
