# Contributing to Kanso VR

Thank you for helping improve Kanso VR. Contributions must preserve patient psychological safety, zero telemetry, and WCAG accessibility.

## Prerequisites

- **Unity Editor:** `2022.3.40f1 LTS` (for scene, prefab, and runtime XR testing).
- **Python Verification Tooling:** Python `>=3.11` and [`uv`](https://docs.astral.sh/uv/) (for static checks without opening Unity).

## Local Checks (Without Unity)

```powershell
uv sync --locked
uv run python tools/kanso_verify.py
uv run pytest
uv run ruff check .
```

## Clinical & Design Guardrails

1. **No Startle Stimuli or Punitive UI:** Never introduce red alert states (`#FF0000` / `#B81D13`), flashing warnings, forced countdown locks, or loud transient SFX. Follow [TONE_OF_VOICE.md](TONE_OF_VOICE.md).
2. **Forest Mineral & Sage Tokens:** Define UI colors through `Assets/Scripts/Core/ThemeTokens.cs` and keep primary text contrast >= `7:1` (WCAG AAA).
3. **Zero Telemetry:** Do not add analytics SDKs, `UnityEngine.Analytics`, `Application.OpenURL`, or remote HTTP calls. Patient session history must remain local (`PatientSessionManager.cs`).
4. **Preserve Safety Clamps:** Keep boundary clamps intact (`xposmove.cs`/`xnegmove.cs` at `±2.85m`, `MoreHeight1.cs` at `<=1.75m`, `vrlook.cs` within `32m..360m`).
5. **Unity `.meta` Discipline:** Whenever modifying scenes or scripts inside Unity Editor, commit both the asset and its matching `.meta` file.

## Pull Request Checklist

- [ ] `uv run python tools/kanso_verify.py` passes with exit code `0`
- [ ] `uv run pytest` and `uv run ruff check .` pass
- [ ] Copy adheres to [TONE_OF_VOICE.md](TONE_OF_VOICE.md) (no ALL-CAPS shouting or medical claims)
- [ ] Tested on Unity `2022.3.40f1` Desktop fallback or OpenXR headset (or explicitly marked untested)
