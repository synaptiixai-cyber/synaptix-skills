# Domain Subskill — Historical, Archaeological & Scientific Artifact Reconstruction

## Studio Defaults
- `theme`: `"archival"` (warm museum lighting & gallery plinth)
- `ground_model`: `true`
- `show_floor_plinth`: `true`
- `show_grid`: `false`

## Geometry Craftsmanship
1. **Separate Documented vs Interpretive Features (Mandatory Epistemic Honesty):**
   - Explicitly separate surviving/documented physical geometry from scholarly interpretive reconstruction into distinct registered `THREE.Group` assemblies (e.g., `Surviving Bronze Gear Train` vs `Reconstructed Outer Casing & Dials`).
   - Give documented components authentic aged materiality (patinated bronze, weathered limestone, carved timber, aged brass) and give interpretive reconstructions a clearly distinguishable treatment (e.g., translucent ghosted acrylic/wire-tint or toggleable "Reconstruction Overlay" slider) so viewers never confuse documented evidence with hypothesis!
2. **Authentic Craft Geometry:**
   - Model carved architectural orders, fluted columns (`LatheGeometry` + radial flutes), bronze gear teeth (`ExtrudeGeometry`), astrolabe/orrery engraved rings (`TorusGeometry` + procedural `CanvasTexture` degree ticks), or ceramic vessel profiles (`LatheGeometry` with wall thickness).
3. **Curatorial Annotations:**
   - Use `studio.registerPart(...)` `specs` for authentic curatorial metadata: `Period`, `Material`, `Evidence Status` (`Documented` vs `Interpretive Reconstruction`), and `Dimensions`. Never invent provenance dates or excavation claims as established fact.

## Recommended Domain Controls (3–5)
- **Reconstruction Visibility / Opacity** slider (`0%` = surviving fragments only → `100%` = full interpretive reconstruction)
- **Material Restoration Mode** selector (`Excavated Patina` / `Original Period Finish` / `Clay Study`)
- **Mechanism / Astronomical Motion** slider (where applicable, e.g., gear rotation, celestial ring alignment)
- **Gallery Raking Light Angle** slider (`studio.setSunPosition(...)`) to inspect surface relief & inscriptions
