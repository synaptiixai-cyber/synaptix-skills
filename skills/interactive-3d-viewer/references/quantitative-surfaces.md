# Domain Subskill — Quantitative 3D Surfaces, Finance, Physics & Terrain

## Studio Defaults
- `theme`: `"scientific"` or `"obsidian"`
- `ground_model`: `true`
- `show_grid`: `true`

## Geometry Craftsmanship
1. **Deterministic Parametric Surface (`BufferGeometry`):**
   - Build a finely tessellated `PlaneGeometry(width, depth, segX, segZ)` (`48–80` segments per axis) rotated `-Math.PI / 2` around X.
   - Evaluate `y = f(u, v)` deterministically per vertex, map height/metric through a **perceptually uniform colormap** (Viridis, Cividis, Plasma, or Slate-to-Amber diverging — **never** arbitrary rainbow HSL!), write `color` BufferAttribute (`vertexColors: true`, `side: THREE.DoubleSide`), and call `geo.computeVertexNormals()`.
   - Update vertex positions & colors in-place (`pos.needsUpdate = true; col.needsUpdate = true; geo.computeVertexNormals();`) when sliders change — zero geometry re-allocation!
2. **Contour Iso-Lines & Calibrated Axes:**
   - Overlay subtle elevation grid / contour lines (`LineSegments` offset `+0.008` in Y) so exact levels remain legible from every angle.
   - Draw calibrated axis ticks and numeric labels onto a procedural `CanvasTexture` floor plate underneath the surface (e.g., Strike / Moneyness `70%–130%`, Expiry `1M–2Y`, IV `%`) and register the Surface, Contour Grid, Slice Plane, and Calibrated Baseplate as distinct inspectable parts.
3. **Synchronized 3D Slice Plane + Live 2D Cross-Section Inset (`overlay_html`):**
   - Mount a compact glassmorphic 2D SVG curve card (`~230×125px`) inside `overlay_html` (`#stage-overlay-slot`) displaying the exact 2D cross-section curve (e.g., Implied Volatility smile at selected expiry `T` or 1D loss slice), synchronized with a glowing translucent vertical slice plane in the 3D scene!
4. **Scientific Honesty:**
   - Never imply an illustrative parametric formula (e.g., synthetic SVI/Black-Scholes smile or Rosenbrock loss landscape) represents live market or empirical data — label it explicitly in the subtitle/specs (e.g., `"Model": "Illustrative SVI Parametric Surface"`).

## Recommended Domain Controls (3–5)
- **2–3 Surface Model Parameters** (e.g., Volatility Skew, Term Structure Slope, Base Level / Spot; or Frequency, Damping, Saddle Curvature)
- **Cross-Section Slice Coordinate** slider (moves the 3D indicator plane and updates the 2D SVG curve inset live)
- **Colormap** selector (`Viridis` / `Cividis` / `Plasma` / `Arctic–Amber`)
- **Contour Iso-Lines** toggle
