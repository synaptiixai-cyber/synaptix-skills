"""
kinetic-3d-blueprint :: assemble.py
===================================
Pure-Python sandbox script that validates a declarative kinetic 3D mechanism
definition (JS) and compiles it into templates/blueprint.html, producing a
single-file, CSP-safe, instant-load interactive 3D engineering blueprint
(`html_app`).

Inputs (injected by SkillScriptRunner into `inputs`):
    mechanism_js    (str)  JavaScript defining `function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth, rng }) { ... }`
    summary         (str)  Concise plain-text summary for the outer chat agent
    title           (str)  Optional browser <title> override (auto-extracted from meta.pageTitle if omitted)
    default_layout  (str)  Optional "auto" (default) | "figure" | "sheet"
    export_filename (str)  Optional PNG export filename (e.g. "seatbelt-retractor.png")

Output (`result`):
    On success: {"html_app": "...", "summary": "...", "_terminal": True}
    On validation failure: {"status": "error", "issues": [...]}
"""

import html
import json
import re

VALID_LAYOUTS = {"auto", "figure", "sheet"}
TEMPLATE_PATH = "templates/blueprint.html"

_CONFIG_BLOCK_RE = re.compile(
    r"/\*\s*__BLUEPRINT_CONFIG__\s*\*/.*?/\*\s*__END_BLUEPRINT_CONFIG__\s*\*/",
    re.DOTALL,
)
_MECH_BLOCK_RE = re.compile(
    r"/\*\s*__MECHANISM_JS__\s*\*/.*?/\*\s*__END_MECHANISM_JS__\s*\*/",
    re.DOTALL,
)
_SCRIPT_TAG_RE = re.compile(r"<\s*/?\s*script\b", re.IGNORECASE)
_TOP_LEVEL_IMPORT_RE = re.compile(r"^\s*import\s+[\w*{]", re.MULTILINE)
_EXPORT_DEFAULT_RE = re.compile(r"^\s*export\s+default\s+", re.MULTILINE)
_EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)
_FORBIDDEN_RUNTIME_RE = re.compile(
    r"\b(?:fetch\s*\(|XMLHttpRequest\b|esm\.sh\b|GLTFLoader\b|RGBELoader\b|EXRLoader\b|TextureLoader\s*\(\s*\)\s*\.load\b|setInterval\s*\(|setTimeout\s*\()"
)
_TRANSMISSION_RE = re.compile(r"\btransmission\s*:")
_HALLUCINATED_THREE_RE = re.compile(
    r"\bTHREE\.(GearGeometry|RatchetGeometry|SpringGeometry|SpiralSpringGeometry|PawlGeometry|RoundedBoxGeometry)\b"
)
_SAFE_FILENAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")
_PAGE_TITLE_RE = re.compile(r"""pageTitle\s*:\s*(['"])(.*?)\1""")
_META_TITLE_RE = re.compile(r"""\btitle\s*:\s*(['"])(.*?)\1""")
_CREATE_MECH_RE = re.compile(r"\bfunction\s+createMechanism\s*\(|\b(?:const|let|var)\s+createMechanism\s*=")


def _strip_comments_and_check_balance(code: str) -> tuple:
    """
    Single-pass JS lexical scanner checking balanced delimiters ({}, (), [])
    and unterminated strings / template literals / block comments.
    Returns (code_without_comments_and_strings, issues_list).
    """
    issues = []
    stack = []  # list of (open_char, line_no)
    template_brace_depths = []  # stack of len(stack) when inside `${...}`
    pairs = {"{": "}", "(": ")", "[": "]"}
    closing = {"}": "{", ")": "(", "]": "["}

    n = len(code)
    i = 0
    line = 1
    out_chars = []
    state = "code"  # code | sq | dq | tpl | line_c | block_c
    state_start_line = 1

    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""

        if ch == "\n":
            line += 1

        if state == "line_c":
            if ch == "\n":
                state = "code"
                out_chars.append("\n")
            i += 1
            continue

        if state == "block_c":
            if ch == "*" and nxt == "/":
                state = "code"
                i += 2
                continue
            if ch == "\n":
                out_chars.append("\n")
            i += 1
            continue

        if state == "sq":
            if ch == "\\":
                i += 2
                continue
            if ch == "\n":
                issues.append(f"Unterminated single-quoted string near line {state_start_line}.")
                state = "code"
                out_chars.append("\n")
                i += 1
                continue
            if ch == "'":
                state = "code"
                out_chars.append("''")
            i += 1
            continue

        if state == "dq":
            if ch == "\\":
                i += 2
                continue
            if ch == "\n":
                issues.append(f"Unterminated double-quoted string near line {state_start_line}.")
                state = "code"
                out_chars.append("\n")
                i += 1
                continue
            if ch == '"':
                state = "code"
                out_chars.append('""')
            i += 1
            continue

        if state == "tpl":
            if ch == "\\":
                i += 2
                continue
            if ch == "$" and nxt == "{":
                template_brace_depths.append(len(stack))
                stack.append(("{", line))
                state = "code"
                out_chars.append("${")
                i += 2
                continue
            if ch == "`":
                state = "code"
                out_chars.append("``")
            elif ch == "\n":
                out_chars.append("\n")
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
            i += 1
            continue
        if ch == '"':
            state = "dq"
            state_start_line = line
            i += 1
            continue
        if ch == "`":
            state = "tpl"
            state_start_line = line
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

        out_chars.append(ch)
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

    return "".join(out_chars), issues


def _normalize_mechanism_js(raw: str) -> str:
    """
    Ensure mechanism_js defines `function createMechanism(...)`.
    If the caller passed an `export default { ... }` module or bare object literal,
    wrap it automatically so minor formatting variations never fail.
    """
    code = raw.strip()
    if _CREATE_MECH_RE.search(code):
        return code
    if _EXPORT_DEFAULT_RE.search(code):
        body = _EXPORT_DEFAULT_RE.sub("return ", code, count=1)
        return f"function createMechanism({{ THREE, HUES, D2R, mod, clamp01, smooth, rng }}) {{\n{body}\n}}"
    if code.startswith("{") and code.endswith("}"):
        return f"function createMechanism({{ THREE, HUES, D2R, mod, clamp01, smooth, rng }}) {{\nreturn {code};\n}}"
    return code


def _validate_mechanism(code: str) -> list:
    issues = []
    if not isinstance(code, str) or len(code.strip()) < 120:
        return [
            "inputs.mechanism_js must be a complete JavaScript definition for "
            "`function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth, rng }) { return { ... }; }`."
        ]

    if _SCRIPT_TAG_RE.search(code):
        issues.append("mechanism_js must not contain `<script>` or `</script>` tags.")

    if _TOP_LEVEL_IMPORT_RE.search(code):
        issues.append(
            "Do not write ES `import` statements in mechanism_js — `THREE`, `HUES`, `D2R`, `mod`, "
            "`clamp01`, `smooth`, and `rng` are passed into `createMechanism(...)`."
        )

    stripped_code, lex_issues = _strip_comments_and_check_balance(code)
    if lex_issues:
        issues.extend(lex_issues)
        return issues

    if not _CREATE_MECH_RE.search(stripped_code):
        issues.append(
            "mechanism_js must define `function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth, rng }) { ... }`."
        )

    # Required mechanism contract fields
    required_patterns = [
        (r"\bmeta\s*:", "mechanism must define `meta: { pageTitle, fig, caption, title, lede, titleBlock }`."),
        (r"\bphases\s*:", "mechanism must define `phases: [...]` with 2-4 color-coded phases."),
        (r"\bdriver\s*:", "mechanism must define `driver: { inputLabel, input, target, degPerSec }`."),
        (r"\bview\s*:", "mechanism must define `view: { target, dir, radius, box }`."),
        (r"\bbuild\s*\(|\bbuild\s*:", "mechanism must implement `build(kit, api)` returning `{ root, pose, callouts, readouts }`."),
        (r"\bpose\s*\(|\bpose\s*:", "model returned by `build(kit, api)` must implement `pose(theta, dt, state)`."),
        (r"\bcallouts\s*:", "model returned by `build(kit, api)` must return `callouts: [{ n, name, at(v, state) }, ...]`."),
    ]
    for pat, msg in required_patterns:
        if not re.search(pat, stripped_code):
            issues.append(msg)

    forbidden = _FORBIDDEN_RUNTIME_RE.search(stripped_code)
    if forbidden:
        issues.append(
            f"Disallowed runtime API '{forbidden.group(0)}'. Use pure procedural Three.js and drive "
            "all motion from `state.theta` inside `pose()` (never fetch/timers)."
        )

    if _EXTERNAL_URL_RE.search(code):
        issues.append(
            "mechanism_js must not contain http(s):// URLs (blocked by CSP connect-src 'none')."
        )

    if _TRANSMISSION_RE.search(stripped_code):
        issues.append(
            "Do not use `transmission:` on MeshPhysicalMaterial (causes multi-pass WebGL stalls). "
            "Use `kit.M.glass` or `kit.ghost(geo)` for cutaway casings and translucent tubes."
        )

    hallucinated = _HALLUCINATED_THREE_RE.search(stripped_code)
    if hallucinated:
        issues.append(
            f"`THREE.{hallucinated.group(1)}` does not exist in Three.js. Use the built-in `kit` helpers: "
            "`kit.gearGeometry`, `kit.ratchetGeometry`, `kit.pawlGeometry`, `kit.springGeometry`, "
            "`kit.spiralSpringGeometry`, `kit.roundedBox`."
        )

    # Check unsafe HTML inside meta.title (only plain text + <em>...</em> allowed)
    title_match = _META_TITLE_RE.search(code)
    if title_match:
        raw_t = title_match.group(2)
        cleaned_t = re.sub(r"</?em>", "", raw_t, flags=re.IGNORECASE)
        if "<" in cleaned_t or ">" in cleaned_t:
            issues.append(
                "meta.title may only contain plain text and a single `<em>...</em>` accent phrase (no other HTML tags)."
            )

    return issues


def _extract_title(code: str, explicit_title: str) -> str:
    if explicit_title and explicit_title.strip():
        return explicit_title.strip()[:120]
    m = _PAGE_TITLE_RE.search(code)
    if m and m.group(2).strip():
        return m.group(2).strip()[:120]
    m2 = _META_TITLE_RE.search(code)
    if m2 and m2.group(2).strip():
        plain = re.sub(r"<[^>]+>", "", m2.group(2)).strip()
        if plain:
            return plain[:120]
    return "Kinetic 3D Blueprint"


def _clean_filename(raw_name: str, fallback_title: str) -> str:
    candidate = (raw_name or "").strip()
    if not candidate:
        slug = _SAFE_FILENAME_RE.sub("-", (fallback_title or "kinetic-blueprint").lower()).strip("-")
        candidate = f"{slug or 'kinetic-blueprint'}.png"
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


def _resolve_mechanism_js(inp: dict) -> str:
    raw = str(inp.get("mechanism_js") or inp.get("scene_js") or "").strip()
    if raw and "\n" not in raw and len(raw) <= 120 and raw.lower().endswith(".js"):
        loaded = _read_workspace_js(raw)
        if loaded:
            return loaded
    if raw:
        return raw

    for key in ("mechanism_file", "mechanism_js_file"):
        explicit = str(inp.get(key) or "").strip()
        if explicit:
            loaded = _read_workspace_js(explicit)
            if loaded:
                return loaded

    for fallback_name in ("mechanism.js", "blueprint.js"):
        loaded = _read_workspace_js(fallback_name)
        if loaded:
            return loaded
    return ""


def _assemble(inp: dict) -> dict:
    raw_js = _resolve_mechanism_js(inp)
    normalized_js = _normalize_mechanism_js(raw_js) if raw_js else ""

    issues = _validate_mechanism(normalized_js)
    if issues:
        return {"status": "error", "issues": issues}

    page_title = _extract_title(normalized_js, str(inp.get("title") or ""))
    default_layout = str(inp.get("default_layout") or "auto").strip().lower()
    if default_layout not in VALID_LAYOUTS:
        default_layout = "auto"
    summary = str(inp.get("summary") or f"Built interactive kinetic 3D blueprint: {page_title}.").strip()

    with open(TEMPLATE_PATH, "r", encoding="utf-8") as fh:
        template = fh.read()

    bp_config = {
        "defaultLayout": default_layout,
        "exportFilename": _clean_filename(str(inp.get("export_filename") or ""), page_title),
    }
    config_json = json.dumps(bp_config, indent=2).replace("<", "\\u003c")

    out = template.replace("{{BLUEPRINT_TITLE}}", html.escape(html.unescape(page_title), quote=True))
    out, cfg_n = _CONFIG_BLOCK_RE.subn(lambda _m: config_json, out, count=1)
    out, mech_n = _MECH_BLOCK_RE.subn(lambda _m: normalized_js, out, count=1)

    if cfg_n != 1 or mech_n != 1:
        return {
            "status": "error",
            "issues": ["Template marker mismatch inside templates/blueprint.html."],
        }

    return {
        "html_app": out,
        "summary": summary,
        "_terminal": True,
    }


result = _assemble(inputs if isinstance(inputs, dict) else {})
