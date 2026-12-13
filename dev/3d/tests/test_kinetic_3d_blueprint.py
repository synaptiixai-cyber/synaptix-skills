"""Offline + sandbox verification tests for skills/kinetic-3d-blueprint."""

import asyncio
import importlib.util
import json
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
SKILL_DIR = REPO_ROOT / "skills" / "kinetic-3d-blueprint"
GOLDEN_SEATBELT = DEV_DIR / "golden" / "seatbelt_mechanism.js"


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


_SSR_CHECKED = False


def _verify_ast_sandbox_compiles(script_code: str) -> None:
    """Ensure scripts/assemble.py passes Synaptix InProcessBackend AST & import policy."""
    global _SSR_CHECKED
    if _SSR_CHECKED:
        return
    fw_runner = WORKSPACES_ROOT / "synaptix_agent_framework" / "common" / "skills" / "skill_script_runner.py"
    if fw_runner.is_file():
        mod = _load_mod("_synaptix_skill_script_runner_3d", fw_runner)
        backend = mod.InProcessBackend()
        backend._compile(script_code, module_attrs=backend._module_attrs)
    _SSR_CHECKED = True


def _run_assemble(inputs: dict) -> dict:
    """Validate scripts/assemble.py against AST policy and execute with skill pack CWD (mirrors gVisor /work)."""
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


def test_compatibility_validator_and_pack_limits():
    all_files = _read_skill_files()
    assert "SKILL.md" in all_files
    assert "scripts/assemble.py" in all_files
    assert "templates/blueprint.html" in all_files
    assert "references/mechanism-api.md" in all_files
    assert "references/mechanical-patterns.md" in all_files

    # Enforce Synaptix SkillExecutor pack limits (256 KiB per file, 2 MiB total)
    total_bytes = 0
    for rel, content in all_files.items():
        b = len(content.encode("utf-8"))
        assert b < 256 * 1024, f"{rel} exceeds 256 KiB limit ({b} bytes)"
        total_bytes += b
    assert total_bytes < 2 * 1024 * 1024

    # Validate against real Synaptix_mcp CompatibilityValidator
    mcp_val = WORKSPACES_ROOT / "Synaptix_mcp" / "app" / "skills" / "compatibility_validator.py"
    if mcp_val.is_file():
        mod = _load_mod("_synaptix_compat_val_3d", mcp_val)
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


def test_golden_seatbelt_compiles_cleanly():
    mech_js = GOLDEN_SEATBELT.read_text(encoding="utf-8")
    out = _run_assemble({
        "mechanism_js": mech_js,
        "summary": "Seatbelt emergency locking retractor with centrifugal clutch and inertial pendulum.",
    })
    assert out.get("_terminal") is True
    assert "html_app" in out
    html_app = out["html_app"]
    assert "<title>How a Seatbelt Retractor Locks</title>" in html_app
    assert "three@0.169.0/build/three.module.min.js" in html_app
    assert "ratchetGeometry" in html_app
    assert "g.material = ownMat" in html_app
    assert "Seatbelt Retractor" in html_app
    assert "/* __MECHANISM_JS__ */" not in html_app
    assert "/* __BLUEPRINT_CONFIG__ */" not in html_app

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

    # Save compiled golden HTML into dev/3d/golden/out for optional browser/node checks
    out_dir = DEV_DIR / "golden" / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "seatbelt_blueprint.html").write_text(html_app, encoding="utf-8")


def test_export_default_auto_wrapping():
    mech_js = GOLDEN_SEATBELT.read_text(encoding="utf-8")
    # Simulate an LLM writing `export default { ... }` without wrapping in createMechanism
    idx = mech_js.index("return {")
    bare = "export default " + mech_js[idx + len("return "):].rstrip()
    if bare.endswith("}"):
        bare = bare[:-1].rstrip()  # strip outer createMechanism closing brace
    # Prepend needed constants before export default (slice after `) {` of createMechanism signature)
    body_start = mech_js.index(") {") + 3
    preamble = mech_js[body_start:idx]
    wrapped_src = preamble + "\n" + bare
    out = _run_assemble({"mechanism_js": wrapped_src, "summary": "Wrapped test"})
    assert out.get("_terminal") is True, f"Unexpected failure: {out}"


def test_validation_catches_broken_js_and_forbidden_patterns():
    valid = GOLDEN_SEATBELT.read_text(encoding="utf-8")

    # 1. Truncated / unclosed brace
    r1 = _run_assemble({"mechanism_js": valid[:-10], "summary": "truncated"})
    assert r1.get("status") == "error"
    assert any("Unclosed" in i or "Unmatched" in i for i in r1["issues"])

    # 2. Unterminated string literal
    r2 = _run_assemble({"mechanism_js": valid.replace("'Free Pull'", "'Free Pull"), "summary": "bad str"})
    assert r2.get("status") == "error"
    assert any("Unterminated" in i for i in r2["issues"])

    # 3. Hallucinated Three.js GearGeometry
    r3 = _run_assemble({"mechanism_js": valid + "\n// test\nconst _x = new THREE.GearGeometry();", "summary": "hallucinated"})
    assert r3.get("status") == "error"
    assert any("THREE.GearGeometry" in i for i in r3["issues"])

    # 4. Forbidden transmission: (WebGL stall)
    r4 = _run_assemble({"mechanism_js": valid.replace("M.glass", "new THREE.MeshPhysicalMaterial({ transmission: 0.6 })"), "summary": "tx"})
    assert r4.get("status") == "error"
    assert any("transmission" in i for i in r4["issues"])

    # 5. Forbidden setTimeout timer
    r5 = _run_assemble({"mechanism_js": valid.replace("const phi = s.phi[0];", "setTimeout(() => {}, 10); const phi = s.phi[0];"), "summary": "timer"})
    assert r5.get("status") == "error"
    assert any("setTimeout" in i for i in r5["issues"])

    # 6. Unsafe HTML inside meta.title
    r6 = _run_assemble({"mechanism_js": valid.replace("<em>seatbelt</em>", "<img src=x onerror=alert(1)>"), "summary": "xss"})
    assert r6.get("status") == "error"
    assert any("meta.title" in i for i in r6["issues"])


if __name__ == "__main__":
    test_compatibility_validator_and_pack_limits()
    test_golden_seatbelt_compiles_cleanly()
    test_export_default_auto_wrapping()
    test_validation_catches_broken_js_and_forbidden_patterns()
    print("ALL KINETIC-3D-BLUEPRINT TESTS PASSED!")
