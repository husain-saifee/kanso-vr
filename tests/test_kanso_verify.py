import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_contrast_ratio_matches_wcag_formula():
    from tools.kanso_verify import contrast_ratio

    assert contrast_ratio("#F3F5F2", "#1E221E") == pytest.approx(14.70, abs=0.05)
    assert contrast_ratio("#9AA299", "#1E221E") == pytest.approx(6.14, abs=0.05)
    assert contrast_ratio("#F3F5F2", "#141614") == pytest.approx(16.59, abs=0.05)
    assert contrast_ratio("#141614", "#76936A") == pytest.approx(5.33, abs=0.05)


def test_verify_repo_passes_on_real_project():
    from tools.kanso_verify import verify_repo

    report = verify_repo(ROOT)
    assert report["passed"] is True, f"Verification failed: {report['errors']}"
    assert report["checks"]["manifest"]["openxr_version"] == "1.8.2"
    assert report["checks"]["manifest"]["unityanalytics_present"] is False
    assert report["checks"]["scenes"]["registered_count"] == 4
    assert report["checks"]["privacy"]["external_call_hits"] == 0
    assert report["checks"]["clinical_bounds"]["claustrophobia_clamp_x"] == 2.85
    assert report["checks"]["clinical_bounds"]["aquaphobia_max_y"] == 1.75
    assert report["checks"]["clinical_bounds"]["acrophobia_min_y"] == 32.0
    assert report["checks"]["clinical_bounds"]["acrophobia_max_y"] == 360.0
    assert report["checks"]["sample_history"]["record_count"] == 3


def test_boundary_missing_root_fails_cleanly(tmp_path: Path):
    from tools.kanso_verify import verify_repo

    missing = tmp_path / "does-not-exist"
    report = verify_repo(missing)
    assert report["passed"] is False
    assert any("does not exist" in err.lower() for err in report["errors"])


def test_detects_analytics_module_leak(tmp_path: Path):
    from tools.kanso_verify import check_manifest

    pkg_dir = tmp_path / "Packages"
    pkg_dir.mkdir(parents=True)
    (pkg_dir / "manifest.json").write_text(
        json.dumps(
            {
                "dependencies": {
                    "com.unity.xr.openxr": "1.8.2",
                    "com.unity.xr.interaction.toolkit": "2.5.4",
                    "com.unity.xr.management": "4.4.1",
                    "com.unity.inputsystem": "1.7.0",
                    "com.unity.modules.unityanalytics": "1.0.0",
                }
            }
        ),
        encoding="utf-8",
    )
    ok, details, errors = check_manifest(tmp_path)
    assert ok is False
    assert details["unityanalytics_present"] is True
    assert any("unityanalytics" in err for err in errors)


def test_detects_invalid_sample_history(tmp_path: Path):
    from tools.kanso_verify import check_sample_history

    sample_dir = tmp_path / "samples"
    sample_dir.mkdir(parents=True)
    (sample_dir / "session_history.sample.json").write_text(
        json.dumps({"records": [{"phobiaType": "Acrophobia"}]}),
        encoding="utf-8",
    )
    ok, _, errors = check_sample_history(tmp_path)
    assert ok is False
    assert errors


def test_cli_help_and_json_output():
    help_res = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "kanso_verify.py"), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert help_res.returncode == 0
    assert "usage" in help_res.stdout.lower()

    json_res = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "kanso_verify.py"), "--root", str(ROOT), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert json_res.returncode == 0, json_res.stderr
    payload = json.loads(json_res.stdout)
    assert payload["passed"] is True
