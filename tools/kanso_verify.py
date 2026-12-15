"""Static verification and clinical-safety invariant checker for Kanso VR."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_RECORD_FIELDS: dict[str, type | tuple[type, ...]] = {
    "date": str,
    "time": str,
    "phobiaType": str,
    "elapsedSeconds": (int, float),
    "durationFormatted": str,
    "parametersSummary": str,
    "completed": bool,
    "peakMetric": (int, float),
}

FORBIDDEN_NETWORK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("UnityEngine.Analytics", re.compile(r"\bUnityEngine\.Analytics\b")),
    ("Application.OpenURL", re.compile(r"\bApplication\.OpenURL\b")),
    ("UnityWebRequest", re.compile(r"\bUnityWebRequest\b")),
    ("HttpClient", re.compile(r"\bHttpClient\b")),
    ("WWW", re.compile(r"\bnew\s+WWW\s*\(|\bWWW\.")),
)


def _relative_luminance(hex_color: str) -> float:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    channels = [int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground_hex: str, background_hex: str) -> float:
    """Compute WCAG 2.2 contrast ratio between two sRGB hex colors."""
    l1 = _relative_luminance(foreground_hex)
    l2 = _relative_luminance(background_hex)
    bright, dark = (l1, l2) if l1 >= l2 else (l2, l1)
    return (bright + 0.05) / (dark + 0.05)


def check_manifest(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Validate Unity package pins and ensure zero analytics modules."""
    manifest_path = root / "Packages" / "manifest.json"
    errors: list[str] = []
    details: dict[str, Any] = {}

    if not manifest_path.is_file():
        return False, details, [f"Missing manifest: {manifest_path}"]

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return False, details, [f"Malformed Packages/manifest.json: {exc}"]

    deps = data.get("dependencies", {})
    if not isinstance(deps, dict):
        return False, details, ["Packages/manifest.json missing 'dependencies' object"]

    required = [
        "com.unity.xr.openxr",
        "com.unity.xr.interaction.toolkit",
        "com.unity.xr.management",
        "com.unity.inputsystem",
    ]
    for pkg in required:
        if pkg not in deps:
            errors.append(f"Missing required XR dependency: {pkg}")

    analytics_pkgs = [k for k in deps if "analytics" in k.lower()]
    details["openxr_version"] = deps.get("com.unity.xr.openxr")
    details["xri_version"] = deps.get("com.unity.xr.interaction.toolkit")
    details["unityanalytics_present"] = len(analytics_pkgs) > 0
    if analytics_pkgs:
        errors.append(f"Telemetry/analytics modules present in manifest: {analytics_pkgs}")

    return len(errors) == 0, details, errors


def check_project_settings(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Verify submitAnalytics=0 and Linear color space in ProjectSettings."""
    ps_path = root / "ProjectSettings" / "ProjectSettings.asset"
    errors: list[str] = []
    details: dict[str, Any] = {}

    if not ps_path.is_file():
        return False, details, [f"Missing ProjectSettings.asset: {ps_path}"]

    text = ps_path.read_text(encoding="utf-8", errors="replace")
    submit_match = re.search(r"^\s*submitAnalytics:\s*(\d+)", text, re.MULTILINE)
    color_match = re.search(r"^\s*m_ActiveColorSpace:\s*(\d+)", text, re.MULTILINE)
    name_match = re.search(r"^\s*productName:\s*(.+)$", text, re.MULTILINE)

    submit_val = int(submit_match.group(1)) if submit_match else None
    color_val = int(color_match.group(1)) if color_match else None
    details["submitAnalytics"] = submit_val
    details["activeColorSpace"] = color_val
    details["productName"] = name_match.group(1).strip() if name_match else None

    if submit_val != 0:
        errors.append(f"Expected submitAnalytics: 0, found {submit_val}")
    if color_val != 1:
        errors.append(f"Expected Linear color space (m_ActiveColorSpace: 1), found {color_val}")

    return len(errors) == 0, details, errors


def check_scenes(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Verify EditorBuildSettings scenes exist on disk and match .meta GUIDs."""
    ebs_path = root / "ProjectSettings" / "EditorBuildSettings.asset"
    errors: list[str] = []
    details: dict[str, Any] = {"scenes": []}

    if not ebs_path.is_file():
        return False, details, [f"Missing EditorBuildSettings.asset: {ebs_path}"]

    text = ebs_path.read_text(encoding="utf-8", errors="replace")
    pattern = re.compile(
        r"enabled:\s*(\d+)\s*\n\s*path:\s*(.+?)\s*\n\s*guid:\s*([0-9a-fA-F]+)",
        re.MULTILINE,
    )
    matches = pattern.findall(text)
    if not matches:
        return False, details, ["No scenes found in EditorBuildSettings.asset"]

    for enabled, rel_path, guid in matches:
        rel_clean = rel_path.strip()
        scene_file = root / rel_clean
        meta_file = root / f"{rel_clean}.meta"
        details["scenes"].append({"path": rel_clean, "enabled": enabled == "1", "guid": guid})

        if not scene_file.is_file():
            errors.append(f"Registered scene missing: {rel_clean}")
        if not meta_file.is_file():
            errors.append(f"Scene .meta missing: {rel_clean}.meta")
        else:
            meta_text = meta_file.read_text(encoding="utf-8", errors="replace")
            guid_match = re.search(r"^guid:\s*([0-9a-fA-F]+)", meta_text, re.MULTILINE)
            if not guid_match or guid_match.group(1).lower() != guid.lower():
                errors.append(f"GUID mismatch for {rel_clean}")

    details["registered_count"] = len(matches)
    return len(errors) == 0, details, errors


def check_meta_integrity(
    root: Path, *, strict_meta: bool = False
) -> tuple[bool, dict[str, Any], list[str]]:
    """Verify .meta pairing and GUID uniqueness across Assets/."""
    assets_dir = root / "Assets"
    errors: list[str] = []
    details: dict[str, Any] = {}

    if not assets_dir.is_dir():
        return False, details, [f"Missing Assets directory: {assets_dir}"]

    guids: dict[str, str] = {}
    orphan_metas = 0
    missing_file_metas = 0

    for item in assets_dir.rglob("*"):
        if item.name.startswith("."):
            continue
        rel = item.relative_to(root).as_posix()
        if item.suffix == ".meta":
            target = item.with_name(item.name[:-5])
            if not target.exists():
                orphan_metas += 1
                errors.append(f"Orphan .meta without target: {rel}")
                continue
            meta_text = item.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"^guid:\s*([0-9a-fA-F]+)", meta_text, re.MULTILINE)
            if not m:
                errors.append(f"Missing guid in .meta: {rel}")
            else:
                g = m.group(1).lower()
                if g in guids:
                    errors.append(f"Duplicate GUID {g}: {rel} and {guids[g]}")
                else:
                    guids[g] = rel
        elif item.is_file():
            meta_file = item.with_name(item.name + ".meta")
            if not meta_file.is_file():
                missing_file_metas += 1
                if strict_meta:
                    errors.append(f"Asset file missing .meta: {rel}")

    details["guid_count"] = len(guids)
    details["orphan_metas"] = orphan_metas
    details["missing_file_metas"] = missing_file_metas
    return len(errors) == 0, details, errors


def check_theme_tokens(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Verify Forest Mineral & Sage WCAG contrast ratios from ThemeTokens.cs."""
    tokens_path = root / "Assets" / "Scripts" / "Core" / "ThemeTokens.cs"
    errors: list[str] = []
    details: dict[str, Any] = {}

    if not tokens_path.is_file():
        return False, details, [f"Missing ThemeTokens.cs: {tokens_path}"]

    text = tokens_path.read_text(encoding="utf-8", errors="replace")
    token_pattern = re.compile(
        r"public\s+static\s+readonly\s+Color\s+(\w+)\s*=.*?//\s*(#[0-9A-Fa-f]{6})",
    )
    tokens = dict(token_pattern.findall(text))
    required = [
        "CanvasBg",
        "SurfacePanel",
        "TextPrimary",
        "TextSecondary",
        "AccentSage",
        "AccentSageText",
    ]
    missing = [k for k in required if k not in tokens]
    if missing:
        return False, details, [f"Missing hex tokens in ThemeTokens.cs: {missing}"]

    primary_on_panel = contrast_ratio(tokens["TextPrimary"], tokens["SurfacePanel"])
    primary_on_canvas = contrast_ratio(tokens["TextPrimary"], tokens["CanvasBg"])
    secondary_on_panel = contrast_ratio(tokens["TextSecondary"], tokens["SurfacePanel"])
    sage_text_on_sage = contrast_ratio(tokens["AccentSageText"], tokens["AccentSage"])

    details["tokens"] = tokens
    details["contrasts"] = {
        "TextPrimary_on_SurfacePanel": round(primary_on_panel, 2),
        "TextPrimary_on_CanvasBg": round(primary_on_canvas, 2),
        "TextSecondary_on_SurfacePanel": round(secondary_on_panel, 2),
        "AccentSageText_on_AccentSage": round(sage_text_on_sage, 2),
    }

    if primary_on_panel < 7.0:
        errors.append(f"Primary text on panel below WCAG AAA 7.0: {primary_on_panel:.2f}")
    if primary_on_canvas < 7.0:
        errors.append(f"Primary text on canvas below WCAG AAA 7.0: {primary_on_canvas:.2f}")
    if secondary_on_panel < 4.5:
        errors.append(f"Secondary text on panel below WCAG AA 4.5: {secondary_on_panel:.2f}")
    if sage_text_on_sage < 4.5:
        errors.append(f"AccentSageText on AccentSage below WCAG AA 4.5: {sage_text_on_sage:.2f}")

    return len(errors) == 0, details, errors


def check_privacy_and_bounds(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Audit C# sources for zero network/telemetry calls and clinical safety bounds."""
    assets_dir = root / "Assets"
    errors: list[str] = []
    hits: list[str] = []

    for cs_file in assets_dir.rglob("*.cs"):
        content = cs_file.read_text(encoding="utf-8", errors="replace")
        for label, pat in FORBIDDEN_NETWORK_PATTERNS:
            if pat.search(content):
                rel = cs_file.relative_to(root).as_posix()
                hits.append(f"{label} in {rel}")

    if hits:
        errors.append(f"Disallowed external/telemetry calls found: {hits}")

    def _extract_const(rel_path: str, const_name: str) -> float | None:
        fp = root / rel_path
        if not fp.is_file():
            return None
        txt = fp.read_text(encoding="utf-8", errors="replace")
        m = re.search(rf"const\s+float\s+{const_name}\s*=\s*(-?\d+(?:\.\d+)?)f\s*;", txt)
        return float(m.group(1)) if m else None

    xpos_clamp = _extract_const("Assets/Room/Scripts/xposmove.cs", "SAFE_CLAMP_X")
    xneg_clamp = _extract_const("Assets/Room/Scripts/xnegmove.cs", "SAFE_CLAMP_X")
    aqua_max = _extract_const("Assets/MoreHeight1.cs", "MAX_WATER_Y")
    acro_min = _extract_const("Assets/vrlook.cs", "MIN_HOVERBOARD_Y")
    acro_max = _extract_const("Assets/vrlook.cs", "MAX_HOVERBOARD_Y")

    bounds = {
        "claustrophobia_clamp_x": xneg_clamp,
        "aquaphobia_max_y": aqua_max,
        "acrophobia_min_y": acro_min,
        "acrophobia_max_y": acro_max,
    }
    if xpos_clamp != -2.85 or xneg_clamp != 2.85:
        errors.append(f"Claustrophobia wall clamp mismatch: xpos={xpos_clamp}, xneg={xneg_clamp}")
    if aqua_max is None or aqua_max > 2.0:
        errors.append(f"Aquaphobia water ceiling out of bounds: {aqua_max}")
    if acro_min is None or acro_max is None or acro_min < 20.0 or acro_max > 400.0:
        errors.append(f"Acrophobia hoverboard bounds out of range: {acro_min}..{acro_max}")

    privacy_details = {"external_call_hits": len(hits), "hits": hits}
    return len(errors) == 0, {"privacy": privacy_details, "clinical_bounds": bounds}, errors


def check_sample_history(root: Path) -> tuple[bool, dict[str, Any], list[str]]:
    """Validate synthetic sample session history against PatientSessionManager schema."""
    sample_path = root / "samples" / "session_history.sample.json"
    errors: list[str] = []
    details: dict[str, Any] = {}

    if not sample_path.is_file():
        return False, details, [f"Missing sample history: {sample_path}"]

    try:
        data = json.loads(sample_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return False, details, [f"Malformed sample JSON: {exc}"]

    records = data.get("records")
    if not isinstance(records, list) or not records:
        return False, details, ["Sample history must contain a non-empty 'records' array"]

    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            errors.append(f"Record {idx} is not an object")
            continue
        for field, expected_type in REQUIRED_RECORD_FIELDS.items():
            if field not in rec:
                errors.append(f"Record {idx} missing required field '{field}'")
            elif not isinstance(rec[field], expected_type):
                errors.append(f"Record {idx} field '{field}' has unexpected type")

    details["record_count"] = len(records)
    return len(errors) == 0, details, errors


def verify_repo(root: Path, *, strict_meta: bool = False) -> dict[str, Any]:
    """Run all static, privacy, accessibility, and schema checks on a Kanso VR repo."""
    if not root.exists() or not root.is_dir():
        return {
            "passed": False,
            "root": str(root),
            "checks": {},
            "errors": [f"Repository root does not exist: {root}"],
        }

    all_errors: list[str] = []
    checks: dict[str, Any] = {}

    for name, fn in (
        ("manifest", check_manifest),
        ("project_settings", check_project_settings),
        ("scenes", check_scenes),
        ("theme_tokens", check_theme_tokens),
        ("sample_history", check_sample_history),
    ):
        ok, details, errs = fn(root)
        checks[name] = details
        if not ok:
            all_errors.extend(errs)

    ok_meta, meta_details, meta_errs = check_meta_integrity(root, strict_meta=strict_meta)
    checks["meta_integrity"] = meta_details
    if not ok_meta:
        all_errors.extend(meta_errs)

    ok_pb, pb_details, pb_errs = check_privacy_and_bounds(root)
    checks["privacy"] = pb_details["privacy"]
    checks["clinical_bounds"] = pb_details["clinical_bounds"]
    if not ok_pb:
        all_errors.extend(pb_errs)

    return {
        "passed": len(all_errors) == 0,
        "root": str(root.resolve()),
        "checks": checks,
        "errors": all_errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="kanso-verify",
        description=(
            "Verify Kanso VR Unity manifests, scene GUIDs, WCAG contrast, and safety bounds."
        ),
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to the Kanso VR repository root (default: repo root).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit full verification report as JSON.",
    )
    parser.add_argument(
        "--strict-meta",
        action="store_true",
        help="Fail if any asset file under Assets/ lacks a generated .meta file.",
    )
    args = parser.parse_args(argv)

    report = verify_repo(args.root, strict_meta=args.strict_meta)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(f"Kanso VR Static Verification: {status}")
        if report["checks"]:
            m = report["checks"].get("manifest", {})
            s = report["checks"].get("scenes", {})
            meta = report["checks"].get("meta_integrity", {})
            t = report["checks"].get("theme_tokens", {}).get("contrasts", {})
            b = report["checks"].get("clinical_bounds", {})
            p = report["checks"].get("privacy", {})
            print(
                f"  OpenXR: {m.get('openxr_version')} | "
                f"Analytics module: {m.get('unityanalytics_present')} | "
                f"External C# calls: {p.get('external_call_hits')}"
            )
            print(
                f"  Build scenes: {s.get('registered_count')} | "
                f"Tracked GUIDs: {meta.get('guid_count')} | "
                f"Orphan .meta: {meta.get('orphan_metas')} | "
                f"Pending .meta: {meta.get('missing_file_metas')}"
            )
            print(
                f"  Contrast (TextPrimary/Panel): {t.get('TextPrimary_on_SurfacePanel')}:1 | "
                f"TextSecondary/Panel: {t.get('TextSecondary_on_SurfacePanel')}:1"
            )
            print(
                f"  Bounds: Claus=+/-{b.get('claustrophobia_clamp_x')}m | "
                f"Aqua<={b.get('aquaphobia_max_y')}m | "
                f"Acro={b.get('acrophobia_min_y')}..{b.get('acrophobia_max_y')}m"
            )
        if report["errors"]:
            print("Errors:")
            for err in report["errors"]:
                print(f"  - {err}")

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
