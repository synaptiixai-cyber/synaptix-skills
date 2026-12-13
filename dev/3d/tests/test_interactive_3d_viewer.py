"""Offline + AST-sandbox + CompatibilityValidator verification tests for skills/interactive-3d-viewer v2.0."""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

DEV_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = DEV_DIR.parents[1]
WORKSPACES_ROOT = REPO_ROOT.parent
SKILL_DIR = REPO_ROOT / "skills" / "interactive-3d-viewer"

_SSR_CHECKED = False


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _read_skill_files() -> dict:
    files = {}
    for p in sorted(SKILL_DIR.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith("."):
            files[p.relative_to(SKILL_DIR).as_posix()] = p.read_text(encoding="utf-8")
    return files


def _verify_ast_sandbox_compiles(script_code: str) -> None:
    global _SSR_CHECKED
    if _SSR_CHECKED:
        return
    fw_runner = WORKSPACES_ROOT / "synaptix_agent_framework" / "common" / "skills" / "skill_script_runner.py"
    if fw_runner.is_file():
        mod = _load_mod("_synaptix_skill_script_runner_i3d", fw_runner)
        backend = mod.InProcessBackend()
        backend._compile(script_code, module_attrs=backend._module_attrs)
    _SSR_CHECKED = True


def _run_assemble(inputs: dict) -> dict:
    all_files = _read_skill_files()
    script_code = all_files["scripts/assemble.py"]
    _verify_ast_sandbox_compiles(script_code)

    old_cwd = os.getcwd()
    try:
        os.chdir(SKILL_DIR)
        ns = {"inputs": inputs}
        exec(compile(script_code, "assemble.py", "exec"), ns)
        return ns["result"]
    finally:
        os.chdir(old_cwd)


GOLDEN_CONTROLS_HTML = """
<div class="control-group">
  <div class="control-label">
    <span>Rotor RPM</span>
    <span class="control-value" id="val-rpm">60%</span>
  </div>
  <input type="range" id="ctrl-rpm" min="0" max="100" step="1" value="60">
</div>
<div class="control-group">
  <div class="control-label">
    <span>Casing Opacity</span>
    <span class="control-value" id="val-casing">100%</span>
  </div>
  <input type="range" id="ctrl-casing" min="15" max="100" step="1" value="100">
</div>
""".strip()

GOLDEN_OVERLAY_HTML = """
<div style="padding:6px 10px;border-radius:8px;background:rgba(15,22,36,0.85);border:1px solid rgba(148,163,184,0.2);font-family:monospace;font-size:11px;">
  Core RPM: <strong id="hud-rpm">7,200</strong>
</div>
""".strip()

GOLDEN_SCENE_JS = """
function buildScene(studio) {
  const { THREE, RoundedBoxGeometry, geo, rng, assembly } = studio;
  const rand = rng(42);

  const matTitanium = new THREE.MeshStandardMaterial({
    color: 0x94a3b8,
    metalness: 0.86,
    roughness: 0.28,
    map: studio.textures.brushedMetal('#8c9bb0', '#dbe4f0'),
  });
  const matShell = new THREE.MeshStandardMaterial({
    color: 0x334155,
    metalness: 0.72,
    roughness: 0.36,
    side: THREE.DoubleSide,
  });
  const matGear = new THREE.MeshStandardMaterial({
    color: 0xd97757,
    metalness: 0.82,
    roughness: 0.24,
  });

  // Outer casing (shell: true, stage: 0)
  const housingGrp = new THREE.Group();
  const housing = new THREE.Mesh(
    geo.lathe([[1.42, -1.6], [1.62, -1.55], [1.62, 1.55], [1.42, 1.6], [1.32, 1.55], [1.32, -1.55], [1.42, -1.6]], 40),
    matShell
  );
  housing.rotation.z = -Math.PI / 2;
  housingGrp.add(housing);
  assembly.add(housingGrp);
  studio.registerPart({
    id: 'housing',
    name: 'Outer Nacelle Casing',
    category: 'Enclosure',
    role: 'Machined pressure shell surrounding the planetary reduction core.',
    specs: { Material: 'Ti-6Al-4V', Wall: '4.2 mm' },
    group: housingGrp,
    explodeVec: new THREE.Vector3(0, 2.2, 0),
    stage: 0,
    shell: true,
  });

  // Planetary gear ring (stage: 1)
  const gearGrp = new THREE.Group();
  const gearMesh = new THREE.Mesh(geo.gearGeometry(20, 1.05, 0.88, 0.32, 0.28), matGear);
  gearMesh.rotation.y = Math.PI / 2;
  gearGrp.add(gearMesh);

  // Instanced bolts around flange
  const boltGeo = geo.xCyl(0.05, 0.14, 10);
  const bolts = geo.instancer(boltGeo, matTitanium, 12);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    bolts.set(i, [0.22, Math.cos(a) * 1.12, Math.sin(a) * 1.12], [0, 0, 0], 1);
  }
  gearGrp.add(bolts.done());
  assembly.add(gearGrp);
  studio.registerPart({
    id: 'gear-stage',
    name: 'Reduction Gear Stage',
    category: 'Drivetrain',
    role: 'High-torque spur reduction ring with 12-bolt carrier flange.',
    specs: { Teeth: '20', Ratio: '3.4:1' },
    group: gearGrp,
    explodeVec: new THREE.Vector3(1.8, 0, 0),
    stage: 1,
  });

  // Inner shaft & mounting block (stage: 2)
  const coreGrp = new THREE.Group();
  const shaft = new THREE.Mesh(geo.xCyl(0.24, 3.1, 24), matTitanium);
  const block = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.7, 0.7, 4, 0.08), matTitanium);
  block.position.x = -1.2 + rand() * 0.01;
  coreGrp.add(shaft, block);
  assembly.add(coreGrp);
  studio.registerPart({
    id: 'core-shaft',
    name: 'Drive Core Shaft',
    category: 'Rotor',
    role: 'Central drive spindle transmitting torque through the housing.',
    specs: { MaxRPM: '12,000', Alloy: 'Inconel 718' },
    group: coreGrp,
    explodeVec: new THREE.Vector3(-1.5, 0, 0),
    stage: 2,
  });

  let rpmPct = 60;
  const ctrlRpm = document.getElementById('ctrl-rpm');
  const valRpm = document.getElementById('val-rpm');
  const hudRpm = document.getElementById('hud-rpm');
  const ctrlCasing = document.getElementById('ctrl-casing');
  const valCasing = document.getElementById('val-casing');

  ctrlRpm.addEventListener('input', (e) => {
    rpmPct = Number(e.target.value);
    valRpm.textContent = `${rpmPct}%`;
    hudRpm.textContent = (rpmPct * 120).toLocaleString();
  });

  ctrlCasing.addEventListener('input', (e) => {
    const pct = Number(e.target.value);
    valCasing.textContent = `${pct}%`;
    studio.setShellXray(pct / 100);
  });

  studio.onUpdate((dt) => {
    const omega = (rpmPct / 100) * 3.2;
    gearGrp.rotation.x += omega * dt;
    coreGrp.rotation.x += omega * 1.8 * dt;
  });

  studio.onReset(() => {
    rpmPct = 60;
    ctrlRpm.value = '60';
    valRpm.textContent = '60%';
    hudRpm.textContent = '7,200';
    ctrlCasing.value = '100';
    valCasing.textContent = '100%';
    studio.setPartOpacity('housing', 1.0);
  });
}
""".strip()


def test_compatibility_validator_and_pack_limits():
    all_files = _read_skill_files()
    assert "SKILL.md" in all_files
    assert "scripts/assemble.py" in all_files
    assert "templates/viewer.html" in all_files

    total_bytes = 0
    for rel, content in all_files.items():
        b = len(content.encode("utf-8"))
        assert b < 256 * 1024, f"{rel} exceeds 256 KiB limit ({b} bytes)"
        total_bytes += b
    assert total_bytes < 2 * 1024 * 1024

    mcp_val = WORKSPACES_ROOT / "Synaptix_mcp" / "app" / "skills" / "compatibility_validator.py"
    if mcp_val.is_file():
        mod = _load_mod("_synaptix_compat_val_i3d", mcp_val)
        validator = mod.CompatibilityValidator()
        spec = SimpleNamespace(
            commit_hash="dev",
            files=[SimpleNamespace(path=p) for p in all_files],
        )
        validator.validate(spec, all_files)
        report = validator.inspect_capabilities(spec, all_files)
        assert report["mentions_playwright_or_browser"] is False
        assert report["python_scripts"] == ["scripts/assemble.py"]
        assert "cdn.jsdelivr.net" in report["external_domains_referenced"]


def test_golden_v2_studio_compiles_and_passes_node_esm_check():
    out = _run_assemble({
        "title": "Planetary Gearbox Cutaway Studio",
        "subtitle": "PBR machined cutaway with staged explode and shell-only sectioning",
        "eyebrow": "MECHANICAL STUDIO",
        "theme": "obsidian",
        "ground_model": False,
        "controls_html": GOLDEN_CONTROLS_HTML,
        "overlay_html": GOLDEN_OVERLAY_HTML,
        "scene_js": GOLDEN_SCENE_JS,
        "summary": "Built planetary gearbox 3D studio.",
    })
    assert out.get("_terminal") is True, f"Assemble failed: {out}"
    html_app = out["html_app"]
    assert "three@0.169.0/build/three.module.min.js" in html_app
    assert "studio-loader" in html_app
    assert "studio-error" in html_app
    assert "setShellXray" in html_app
    assert "/* __BUILD_SCENE__ */" not in html_app
    assert "/* __STUDIO_CONFIG__ */" not in html_app

    # Verify compiled <script type="module"> passes Node.js ESM syntax check if node is installed
    node_bin = shutil.which("node")
    if node_bin:
        m = re.search(r'<script\s+type="module">([\s\S]*?)</script>', html_app)
        assert m, "Compiled HTML missing <script type='module'> block"
        proc = subprocess.run(
            [node_bin, "--input-type=module", "--check"],
            input=m.group(1),
            text=True,
            capture_output=True,
        )
        assert proc.returncode == 0, f"Node ESM syntax check failed:\n{proc.stderr}"

    out_dir = DEV_DIR / "golden" / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "gearbox_studio.html").write_text(html_app, encoding="utf-8")


def test_v1_backwards_compatibility():
    v1_scene = """
    function buildScene(studio) {
      const { THREE, RoundedBoxGeometry, assembly } = studio;
      const g = new THREE.Group();
      g.add(new THREE.Mesh(
        new RoundedBoxGeometry(2, 2, 2, 4, 0.15),
        new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.7, roughness: 0.25 })
      ));
      assembly.add(g);
      studio.registerPart({
        id: 'box',
        name: 'Cube',
        category: 'Test',
        role: 'Backwards compatible v1 part.',
        specs: { Size: '2m' },
        group: g,
        explodeVec: new THREE.Vector3(0, 1, 0),
      });
    }
    """.strip()
    out = _run_assemble({
        "title": "V1 Compatibility Test",
        "subtitle": "Legacy scene test",
        "eyebrow": "TEST",
        "theme": "archival",
        "controls_html": "",
        "scene_js": v1_scene,
        "summary": "V1 compatible",
    })
    assert out.get("_terminal") is True, f"V1 compat failed: {out}"


def test_validation_catches_broken_js_missing_dom_ids_and_forbidden_apis():
    base = {
        "title": "Validation Test",
        "subtitle": "Sub",
        "eyebrow": "TEST",
        "theme": "obsidian",
        "controls_html": GOLDEN_CONTROLS_HTML,
        "overlay_html": GOLDEN_OVERLAY_HTML,
        "scene_js": GOLDEN_SCENE_JS,
        "summary": "test",
    }

    # 1. Truncated / unclosed brace
    r1 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS[:-8]})
    assert r1.get("status") == "error"
    assert any("Unclosed" in i or "Unmatched" in i for i in r1["issues"])

    # 2. Unterminated string literal
    r2 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS.replace("'housing'", "'housing")})
    assert r2.get("status") == "error"
    assert any("Unterminated" in i for i in r2["issues"])

    # 3. Missing DOM ID referenced by getElementById
    r3 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS.replace("'ctrl-rpm'", "'ctrl-rpm-typo'")})
    assert r3.get("status") == "error"
    assert any("ctrl-rpm-typo" in i for i in r3["issues"])

    # 4. Forbidden fetch("...") (checks trailing word-boundary fix!)
    r4 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS.replace("const rand = rng(42);", "fetch('data.json'); const rand = rng(42);")})
    assert r4.get("status") == "error"
    assert any("fetch" in i for i in r4["issues"])

    # 5. Forbidden transmission: on MeshPhysicalMaterial
    r5 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS.replace("roughness: 0.36,", "roughness: 0.06, transmission: 0.8,")})
    assert r5.get("status") == "error"
    assert any("transmission" in i for i in r5["issues"])

    # 6. Hallucinated THREE.GearGeometry
    r6 = _run_assemble({**base, "scene_js": GOLDEN_SCENE_JS.replace("geo.gearGeometry", "new THREE.GearGeometry")})
    assert r6.get("status") == "error"
    assert any("THREE.GearGeometry" in i for i in r6["issues"])

    # 7. studio.geo.* BufferGeometry mistakenly treated as a THREE.Mesh (.position / .material)
    bad_geo_scene = GOLDEN_SCENE_JS.replace(
        "const shaft = new THREE.Mesh(geo.xCyl(0.24, 3.1, 24), matTitanium);",
        "const shaft = studio.geo.yCyl(0.24, 3.1); shaft.material = matTitanium; shaft.position.set(0, 1, 0);",
    )
    r7 = _run_assemble({**base, "scene_js": bad_geo_scene})
    assert r7.get("status") == "error"
    assert any("BufferGeometry" in i and "shaft" in i for i in r7["issues"])


if __name__ == "__main__":
    test_compatibility_validator_and_pack_limits()
    test_golden_v2_studio_compiles_and_passes_node_esm_check()
    test_v1_backwards_compatibility()
    test_validation_catches_broken_js_missing_dom_ids_and_forbidden_apis()
    print("ALL INTERACTIVE-3D-VIEWER V2 TESTS PASSED!")
