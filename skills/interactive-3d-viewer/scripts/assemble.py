"""
interactive-3d-viewer :: assemble.py
====================================
Pure-Python sandbox script that validates a generated procedural Three.js scene
and splices it cleanly into templates/viewer.html, producing a complete,
CSP-safe, single-file interactive 3D studio deliverable (`html_app`).

Inputs (injected by SkillScriptRunner into `inputs`):
    title           (str)   Studio title displayed in header & <title>
    subtitle        (str)   Concise 1-line subtitle
    eyebrow         (str)   Short uppercase category eyebrow (e.g. "AEROSPACE CUTAWAY")
    theme           (str)   "obsidian" | "archival" | "daylight" | "scientific"
    ground_model    (bool)  True to rest model on y=0 stage; False for floating hero
    show_floor_plinth (bool) Optional, default True
    show_grid       (bool)  Optional, default True
    show_labels     (bool)  Optional, default True
    auto_rotate     (bool)  Optional, default False
    camera_fov      (num)   Optional, default 40
    hero_direction  (list)  Optional [x, y, z] direction vector for Iso preset
    export_filename (str)   Optional PNG filename (e.g. "turbofan-cutaway.png")
    controls_html   (str)   HTML markup for 3-5 domain controls inside #domain-controls
    overlay_html    (str)   Optional HTML markup for #stage-overlay-slot (e.g. 2D slice card)
    scene_js        (str)   JavaScript defining `function buildScene(studio) { ... }`
    summary         (str)   Concise plain-text summary for the outer agent

Output (`result`):
    On success: {"html_app": "...", "summary": "...", "_terminal": True}
    On validation failure: {"status": "error", "issues": [...]}
"""

import html
import json
import re

VALID_THEMES = {"obsidian", "archival", "daylight", "scientific"}
TEMPLATE_PATH = "templates/viewer.html"

BUILTIN_DOM_IDS = {
    "domain-controls-section",
    "domain-controls",
    "val-explode",
    "ctrl-explode",
    "btn-slice-scope",
    "val-slice",
    "ctrl-slice-axis",
    "ctrl-slice",
    "btn-labels",
    "btn-xray",
    "btn-wireframe",
    "btn-rotate",
    "btn-grid",
    "part-count",
    "parts-list",
    "btn-reset",
    "btn-export",
    "viewport-stage",
    "studio-loader",
    "studio-error",
    "studio-error-msg",
    "stage-overlay-slot",
    "camera-hud",
    "callout-layer",
    "callout-svg",
    "inspector-card",
    "insp-cat",
    "insp-name",
    "insp-isolate",
    "insp-close",
    "insp-role",
    "insp-specs",
    "webgl-fallback",
}

_CONFIG_BLOCK_RE = re.compile(
    r"/\*\s*__STUDIO_CONFIG__\s*\*/.*?/\*\s*__END_STUDIO_CONFIG__\s*\*/",
    re.DOTALL,
)
_SCENE_BLOCK_RE = re.compile(
    r"/\*\s*__BUILD_SCENE__\s*\*/.*?/\*\s*__END_BUILD_SCENE__\s*\*/",
    re.DOTALL,
)
_EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)
_TOP_LEVEL_IMPORT_RE = re.compile(r"^\s*import\s+[\w*{]", re.MULTILINE)
_FORBIDDEN_RUNTIME_RE = re.compile(
    r"\b(?:fetch\s*\(|XMLHttpRequest\b|esm\.sh\b|GLTFLoader\b|RGBELoader\b|EXRLoader\b|TextureLoader\s*\(\s*\)\s*\.load\b)"
)
_TRANSMISSION_RE = re.compile(r"\btransmission\s*:")
_HALLUCINATED_THREE_RE = re.compile(
    r"\bTHREE\.(GearGeometry|RatchetGeometry|SpringGeometry|SpiralSpringGeometry|PawlGeometry|RoundedBoxGeometry)\b"
)
_SCRIPT_TAG_RE = re.compile(r"<\s*/?\s*script\b", re.IGNORECASE)
_SAFE_FILENAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")
_HTML_ID_RE = re.compile(r"""\bid\s*=\s*(['"])([^'"]+)\1""")
_JS_GET_BY_ID_RE = re.compile(r"""\bgetElementById\s*\(\s*(['"])([^'"]+)\1\s*\)""")
_JS_ASSIGN_ID_RE = re.compile(
    r"""(?:\.id\s*=\s*|setAttribute\s*\(\s*['"]id['"]\s*,\s*)(['"])([^'"]+)\1"""
)
_GEO_ASSIGN_RE = re.compile(
    r"""\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:studio\.)?geo\.(?:xCyl|yCyl|zCyl|roundedBox|lathe|sweep|arc|hull|gearGeometry|ratchetGeometry|pawlGeometry|springGeometry|spiralSpringGeometry)\s*\("""
)


def _strip_comments_and_check_balance(code: str) -> tuple:
    """
    Single-pass JS lexical scanner verifying balanced delimiters ({}, (), [])
    and unterminated strings / template literals / block comments.
    Returns (code_without_comments_and_strings, code_without_comments, issues_list).
    """
    issues = []
    stack = []
    template_brace_depths = []
    pairs = {"{": "}", "(": ")", "[": "]"}
    closing = {"}": "{", ")": "(", "]": "["}

    n = len(code)
    i = 0
    line = 1
    out_stripped = []
    out_uncommented = []
    state = "code"
    state_start_line = 1

    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""

        if ch == "\n":
            line += 1

        if state == "line_c":
            if ch == "\n":
                state = "code"
                out_stripped.append("\n")
                out_uncommented.append("\n")
            i += 1
            continue

        if state == "block_c":
            if ch == "*" and nxt == "/":
                state = "code"
                i += 2
                continue
            if ch == "\n":
                out_stripped.append("\n")
                out_uncommented.append("\n")
            i += 1
            continue

        if state == "sq":
            out_uncommented.append(ch)
            if ch == "\\":
                if i + 1 < n:
                    out_uncommented.append(code[i + 1])
                i += 2
                continue
            if ch == "\n":
                issues.append(f"Unterminated single-quoted string near line {state_start_line}.")
                state = "code"
                out_stripped.append("\n")
                i += 1
                continue
            if ch == "'":
                state = "code"
                out_stripped.append("''")
            i += 1
            continue

        if state == "dq":
            out_uncommented.append(ch)
            if ch == "\\":
                if i + 1 < n:
                    out_uncommented.append(code[i + 1])
                i += 2
                continue
            if ch == "\n":
                issues.append(f"Unterminated double-quoted string near line {state_start_line}.")
                state = "code"
                out_stripped.append("\n")
                i += 1
                continue
            if ch == '"':
                state = "code"
                out_stripped.append('""')
            i += 1
            continue

        if state == "tpl":
            out_uncommented.append(ch)
            if ch == "\\":
                if i + 1 < n:
                    out_uncommented.append(code[i + 1])
                i += 2
                continue
            if ch == "$" and nxt == "{":
                out_uncommented.append("{")
                template_brace_depths.append(len(stack))
                stack.append(("{", line))
                state = "code"
                out_stripped.append("${")
                i += 2
                continue
            if ch == "`":
                state = "code"
                out_stripped.append("``")
            elif ch == "\n":
                out_stripped.append("\n")
            i += 1
            continue

        # state == "code"
        if ch == "/" and nxt == "/":
            state = "line_c"
            i += 2
            continue
        if ch == "/" and nxt == "*":
            state = "block_c"
            state_start_line = line
            i += 2
            continue
        if ch == "'":
            state = "sq"
            state_start_line = line
            out_uncommented.append(ch)
            i += 1
            continue
        if ch == '"':
            state = "dq"
            state_start_line = line
            out_uncommented.append(ch)
            i += 1
            continue
        if ch == "`":
            state = "tpl"
            state_start_line = line
            out_uncommented.append(ch)
            i += 1
            continue

        if ch in pairs:
            stack.append((ch, line))
        elif ch in closing:
            if not stack or stack[-1][0] != closing[ch]:
                expected = pairs[stack[-1][0]] if stack else "nothing"
                issues.append(
                    f"Unmatched '{ch}' at line {line} (expected '{expected}'). Check braces/brackets."
                )
                break
            stack.pop()
            if ch == "}" and template_brace_depths and len(stack) == template_brace_depths[-1]:
                template_brace_depths.pop()
                state = "tpl"
                state_start_line = line

        out_stripped.append(ch)
        out_uncommented.append(ch)
        i += 1

    if not issues:
        if state == "block_c":
            issues.append(f"Unterminated block comment starting at line {state_start_line}.")
        elif state == "sq":
            issues.append(f"Unterminated single-quoted string starting at line {state_start_line}.")
        elif state == "dq":
            issues.append(f"Unterminated double-quoted string starting at line {state_start_line}.")
        elif state == "tpl":
            issues.append(f"Unterminated template literal starting at line {state_start_line}.")
        elif stack:
            opener, open_line = stack[-1]
            issues.append(
                f"Unclosed '{opener}' opened at line {open_line} (missing closing '{pairs[opener]}'). "
                "Output may have been truncated."
            )

    return "".join(out_stripped), "".join(out_uncommented), issues


def _validate_scene(scene_js: str, controls_html: str, overlay_html: str) -> list:
    issues = []
    if not isinstance(scene_js, str) or len(scene_js.strip()) < 80:
        issues.append(
            "inputs.scene_js must be a non-empty JavaScript string defining function buildScene(studio) { ... }."
        )
        return issues

    if _SCRIPT_TAG_RE.search(scene_js):
        issues.append("scene_js must not contain `<script>` or `</script>` tags.")

    if _TOP_LEVEL_IMPORT_RE.search(scene_js):
        issues.append(
            "Do not write ES `import` statements in scene_js — `THREE`, `RoundedBoxGeometry`, and `geo` are "
            "already provided on the `studio` argument (`const { THREE, RoundedBoxGeometry, geo } = studio;`)."
        )

    stripped_code, uncommented_code, lex_issues = _strip_comments_and_check_balance(scene_js)
    if lex_issues:
        issues.extend(lex_issues)
        return issues

    if not re.search(r"\bfunction\s+buildScene\s*\(|\b(?:const|let|var)\s+buildScene\s*=", stripped_code):
        issues.append("scene_js must define `function buildScene(studio) { ... }`.")

    if "registerPart" not in stripped_code:
        issues.append(
            "scene_js must call `studio.registerPart(...)` for major sub-assemblies so Explode View, "
            "Part Inspector, visibility toggles, and 3D callout pins work."
        )

    forbidden_match = _FORBIDDEN_RUNTIME_RE.search(stripped_code)
    if forbidden_match:
        issues.append(
            f"scene_js uses disallowed external asset/network API '{forbidden_match.group(0)}'. "
            "All geometry and textures must be procedural (zero external fetches)."
        )

    if _EXTERNAL_URL_RE.search(uncommented_code):
        issues.append(
            "scene_js must not contain external http(s):// URLs (blocked by connect-src 'none'). "
            "Use procedural Three.js geometry and studio.textures helpers instead."
        )

    if _TRANSMISSION_RE.search(stripped_code):
        issues.append(
            "Do not use `transmission:` on MeshPhysicalMaterial (triggers slow multi-pass WebGL stalls). "
            "Use `transparent: true, opacity: 0.28–0.42, roughness: 0.08, clearcoat: 1.0` instead."
        )

    hallucinated = _HALLUCINATED_THREE_RE.search(stripped_code)
    if hallucinated:
        ctor = hallucinated.group(1)
        hint = (
            "`studio.RoundedBoxGeometry`"
            if ctor == "RoundedBoxGeometry"
            else "`studio.geo.gearGeometry / ratchetGeometry / pawlGeometry / springGeometry / spiralSpringGeometry`"
        )
        issues.append(
            f"`THREE.{ctor}` does not exist on the THREE namespace. Use {hint} instead."
        )

    if controls_html and _SCRIPT_TAG_RE.search(controls_html):
        issues.append("controls_html must be pure HTML controls — put all JavaScript event listeners inside scene_js.")

    if overlay_html and _SCRIPT_TAG_RE.search(overlay_html):
        issues.append("overlay_html must be pure HTML/SVG markup — put all JavaScript updates inside scene_js.")

    # Cross-check document.getElementById('...') calls in scene_js against declared HTML IDs
    declared_ids = set(BUILTIN_DOM_IDS)
    for html_chunk in (controls_html or "", overlay_html or ""):
        for _q, dom_id in _HTML_ID_RE.findall(html_chunk):
            declared_ids.add(dom_id)
    # Also allow IDs dynamically created inside scene_js (via innerHTML, el.id =, or setAttribute)
    for _q, dom_id in _HTML_ID_RE.findall(uncommented_code):
        declared_ids.add(dom_id)
    for _q, dom_id in _JS_ASSIGN_ID_RE.findall(uncommented_code):
        declared_ids.add(dom_id)

    missing_ids = []
    for _q, ref_id in _JS_GET_BY_ID_RE.findall(uncommented_code):
        if ref_id not in declared_ids and ref_id not in missing_ids:
            missing_ids.append(ref_id)
    if missing_ids:
        issues.append(
            f"scene_js calls document.getElementById() for undeclared DOM ID(s): {', '.join(missing_ids)}. "
            "Declare matching id=\"...\" attributes inside controls_html or overlay_html."
        )

    # Catch BufferGeometry from studio.geo.* mistakenly treated as a THREE.Mesh (.position / .material / .rotation)
    bad_geo_vars = []
    for var_name in _GEO_ASSIGN_RE.findall(stripped_code):
        if var_name in bad_geo_vars:
            continue
        if re.search(rf"\b{re.escape(var_name)}\.(?:position|rotation|scale|material)\b", stripped_code):
            bad_geo_vars.append(var_name)
    if bad_geo_vars:
        issues.append(
            f"`studio.geo.*` returns a THREE.BufferGeometry (NOT a THREE.Mesh), so `{', '.join(bad_geo_vars)}` "
            "has no `.position`/`.rotation`/`.scale`/`.material`. Wrap it with "
            "`const mesh = new THREE.Mesh(studio.geo.yCyl(...), mat);` first."
        )

    return issues


def _clean_filename(raw_name: str, fallback_title: str) -> str:
    candidate = (raw_name or "").strip()
    if not candidate:
        slug = _SAFE_FILENAME_RE.sub("-", (fallback_title or "3d-studio").lower()).strip("-")
        candidate = f"{slug or '3d-studio'}.png"
    candidate = _SAFE_FILENAME_RE.sub("-", candidate).strip("-")
    for ext in (".html", ".htm"):
        if candidate.lower().endswith(ext):
            candidate = candidate[: -len(ext)]
    if not candidate.lower().endswith(".png"):
        candidate = f"{candidate}.png"
    return candidate[:80]


def _read_workspace_js(path: str) -> str:
    clean = (path or "").strip().lstrip("./")
    if not clean or ".." in clean or clean.startswith("/") or not clean.lower().endswith(".js"):
        return ""
    try:
        with open(clean, "r", encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def _resolve_scene_js(inp: dict) -> str:
    raw = str(inp.get("scene_js") or "").strip()
    if raw and "\n" not in raw and len(raw) <= 120 and raw.lower().endswith(".js"):
        loaded = _read_workspace_js(raw)
        if loaded:
            return loaded
    if raw:
        return raw

    explicit_file = str(inp.get("scene_js_file") or inp.get("scene_file") or "").strip()
    if explicit_file:
        loaded = _read_workspace_js(explicit_file)
        if loaded:
            return loaded

    for fallback_name in ("scene.js", "build_scene.js"):
        loaded = _read_workspace_js(fallback_name)
        if loaded:
            return loaded
    return ""


def _normalize_hero_dir(raw_dir) -> list:
    if isinstance(raw_dir, (list, tuple)) and len(raw_dir) == 3:
        try:
            vals = [float(v) for v in raw_dir]
            if any(abs(v) > 1e-4 for v in vals):
                return vals
        except (TypeError, ValueError):
            pass
    return [1.15, 0.72, 1.25]


def _assemble(inp: dict) -> dict:
    title = str(inp.get("title") or "Interactive 3D Studio").strip()[:120]
    subtitle = str(inp.get("subtitle") or "Procedural WebGL Interactive Viewer").strip()[:220]
    eyebrow = str(inp.get("eyebrow") or "3D STUDIO").strip()[:48]
    theme = str(inp.get("theme") or "obsidian").strip().lower()
    if theme not in VALID_THEMES:
        theme = "obsidian"

    controls_html = str(inp.get("controls_html") or "").strip()
    overlay_html = str(inp.get("overlay_html") or "").strip()
    scene_js = _resolve_scene_js(inp)
    summary = str(inp.get("summary") or f"Built interactive 3D studio: {title}.").strip()

    issues = _validate_scene(scene_js, controls_html, overlay_html)
    if issues:
        return {"status": "error", "issues": issues}

    with open(TEMPLATE_PATH, "r", encoding="utf-8") as fh:
        template = fh.read()

    raw_fov = inp.get("camera_fov", 40)
    try:
        camera_fov = max(24, min(65, float(raw_fov)))
    except (TypeError, ValueError):
        camera_fov = 40

    studio_config = {
        "theme": theme,
        "exportFilename": _clean_filename(str(inp.get("export_filename") or ""), title),
        "groundModel": bool(inp.get("ground_model", True)),
        "showFloorPlinth": bool(inp.get("show_floor_plinth", True)),
        "autoRotate": bool(inp.get("auto_rotate", False)),
        "showLabels": bool(inp.get("show_labels", True)),
        "showGrid": bool(inp.get("show_grid", True)),
        "cameraFov": camera_fov,
        "heroDirection": _normalize_hero_dir(inp.get("hero_direction")),
    }
    config_json = json.dumps(studio_config, indent=2).replace("<", "\\u003c")

    out = template
    out = out.replace("{{STUDIO_TITLE}}", html.escape(html.unescape(title), quote=True))
    out = out.replace("{{STUDIO_SUBTITLE}}", html.escape(html.unescape(subtitle), quote=True))
    out = out.replace("{{STUDIO_EYEBROW}}", html.escape(html.unescape(eyebrow), quote=True))
    out = out.replace("<!-- __DOMAIN_CONTROLS__ -->", controls_html)
    out = out.replace("<!-- __STAGE_OVERLAY__ -->", overlay_html)

    out, cfg_n = _CONFIG_BLOCK_RE.subn(lambda _m: config_json, out, count=1)
    out, scn_n = _SCENE_BLOCK_RE.subn(lambda _m: scene_js, out, count=1)

    if cfg_n != 1 or scn_n != 1:
        return {
            "status": "error",
            "issues": ["Template marker mismatch inside templates/viewer.html."],
        }

    return {
        "html_app": out,
        "summary": summary,
        "_terminal": True,
    }


result = _assemble(inputs if isinstance(inputs, dict) else {})
