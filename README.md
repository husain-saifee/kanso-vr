<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-light.png">
  <img alt="Kanso VR banner showing Horizon Enso mark and OpenXR 1.8.2 / Unity 2022.3 LTS / Zero Telemetry / WCAG AAA 14.70:1 tags" src="docs/assets/hero-dark.png" width="880">
</picture>

# Kanso VR (簡素)

**Accessibility-first OpenXR virtual reality exposure therapy platform built for composure, patient agency, and zero-telemetry local workflows.**

[![License: MIT](https://img.shields.io/github/license/husain-saifee/kanso-vr?style=flat-square&color=76936A&labelColor=1E221E)](LICENSE)
[![Last Commit](https://img.shields.io/github/last-commit/husain-saifee/kanso-vr?style=flat-square&color=76936A&labelColor=1E221E)](https://github.com/husain-saifee/kanso-vr/commits/main)
[![Repo Size](https://img.shields.io/github/repo-size/husain-saifee/kanso-vr?style=flat-square&color=343A34&labelColor=1E221E)](https://github.com/husain-saifee/kanso-vr)
[![Stars](https://img.shields.io/github/stars/husain-saifee/kanso-vr?style=flat-square&color=343A34&labelColor=1E221E)](https://github.com/husain-saifee/kanso-vr/stargazers)
<br/>
![Unity 2022.3.40f1](https://img.shields.io/badge/Unity-2022.3.40f1_LTS-1E221E?style=flat-square&labelColor=141614)
![OpenXR 1.8.2](https://img.shields.io/badge/OpenXR-1.8.2-1E221E?style=flat-square&labelColor=141614)
![Privacy Zero Telemetry](https://img.shields.io/badge/Telemetry-Zero_Network_Calls-76936A?style=flat-square&labelColor=141614)
![Python >=3.11](https://img.shields.io/badge/Verification-Python_3.11%2B_%2F_uv-343A34?style=flat-square&labelColor=141614)

[Overview](#overview) ·
[Outcomes](#outcomes) ·
[Architecture](#architecture) ·
[Quickstart](#quickstart) ·
[Usage](#usage) ·
[Configuration](#configuration) ·
[Testing](#testing) ·
[Roadmap](#roadmap)

</div>

---

<a id="overview"></a>
## Overview

Kanso VR is a Unity `2022.3.40f1` LTS and OpenXR exposure therapy platform covering claustrophobia, aquaphobia, and acrophobia for Meta Quest, PCVR, and desktop keyboard/mouse fallback. Traditional VR exposure prototypes often use consumer-game countdowns, flashing red warnings, and sudden horn SFX that spike patient distress. Kanso VR replaces those triggers with calibrated physical safety clamps, a procedural 432 Hz harmonic audio bed, tactile world-space UI (`14.70:1` primary contrast), and strictly local JSON session logs.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-overview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-overview-light.png">
  <img alt="Kanso VR system specification card derived from ProjectSettings, Packages/manifest.json, ThemeTokens.cs, and scene controllers" src="docs/assets/architecture-overview-dark.png" width="880">
</picture>
<br/>
<sub><strong>System specification card (T2 derived):</strong> verified package pins, 4-scene build order, Forest Mineral &amp; Sage palette tokens, and measured WCAG 2.2 contrast ratios.</sub>
</div>

---

<a id="outcomes"></a>
## Outcomes & Clinical Safeguards

- **Calibrated Boundary Clamping:** Enclosed Space walls ease over the final `0.8 m` and stop at `x = ±2.85 m` ([`xposmove.cs`](Assets/Room/Scripts/xposmove.cs), [`xnegmove.cs`](Assets/Room/Scripts/xnegmove.cs)); Rising Water follows a sinusoidal surge capped at `y <= 1.75 m` ([`MoreHeight1.cs`](Assets/MoreHeight1.cs)); High Elevation anchors the player rig to a critically damped hoverboard (`SmoothDamp`, `0.45 s`) clamped between `32.0 m` and `360.0 m` ([`vrlook.cs`](Assets/vrlook.cs)).
- **Non-Punitive Session Pacing:** Each scenario waits for a `5.0 s` settling window (or immediate `Space`/`Enter`/click confirmation) before stimuli begin, and closes on a spring-animated review card without forced countdown locks ([`TherapySessionRitual.cs`](Assets/Scripts/VR/TherapySessionRitual.cs)).
- **Accidental-Exit Prevention:** [`VREmergencyExitBeacon.cs`](Assets/Scripts/VR/VREmergencyExitBeacon.cs) places a click-activated *"Return to Menu"* slate in every scene (`EnsureBeaconInScene`) so looking around never triggers an unintended exit; [`VRInGamePauseMenu.cs`](Assets/Scripts/VR/VRInGamePauseMenu.cs) pauses `Time.timeScale` via controller Menu/`Y`/`B` or `Esc`/`P`.
- **Procedural Acoustics & Subtitles:** [`TherapyAudioManager.cs`](Assets/Scripts/Core/TherapyAudioManager.cs) synthesizes a `216 + 432 + 648 Hz` menu bed, silences stray scene `AudioSource` tracks, applies low-pass cutoff modulation (`22 kHz -> 6 kHz` in room confinement; `22 kHz -> 650 Hz` under rising water), and broadcasts captions to [`TherapyCaptionUI.cs`](Assets/Scripts/VR/TherapyCaptionUI.cs).
- **Verified Zero-Telemetry Privacy:** `com.unity.modules.unityanalytics` is absent from [`Packages/manifest.json`](Packages/manifest.json), `submitAnalytics` is `0` in [`ProjectSettings.asset`](ProjectSettings/ProjectSettings.asset), legacy social links in [`FOLLOW.cs`](Assets/Menu/FOLLOW.cs) are disabled, and static scans detect `0` outbound C# network calls.

<div align="center">
<img alt="Three-panel chart plotting Claustrophobia wall deceleration, Aquaphobia sinusoidal water surge, and Acrophobia SmoothDamp hoverboard elevation derived from C# constants" src="docs/assets/safety-envelopes.png" width="880">
<br/>
<sub><strong>Physical safety envelopes (T2 derived):</strong> trajectories simulated directly from <code>xposmove.cs</code>, <code>MoreHeight1.cs</code>, and <code>vrlook.cs</code> step and clamp equations across intensity presets.</sub>
</div>

<br/>

<div align="center">
<img alt="Three-panel chart showing 432 Hz harmonic synthesis waveform, room and water low-pass cutoff curves, and measured WCAG 2.2 luminance contrast bars" src="docs/assets/acoustic-wcag-profile.png" width="880">
<br/>
<sub><strong>Acoustics &amp; WCAG 2.2 profile (T2 derived):</strong> procedural 432 Hz waveform and low-pass curves from <code>TherapyAudioManager.cs</code> alongside measured contrast ratios from <code>ThemeTokens.cs</code>.</sub>
</div>

---

<a id="architecture"></a>
## Architecture

```mermaid
flowchart TD
    Menu["Main Menu Sanctuary (Index 0)<br/>mainmenu.cs + VRWorldSpaceCanvasHelper"] -->|"Select scenario + 350ms audio pre-roll"| Fade["VRFadeManager<br/>FadeAndLoadScene"]
    Fade -->|"Index 1"| Claus["Enclosed Space (Claustrophobia)<br/>StartVr + xposmove / xnegmove"]
    Fade -->|"Index 2"| Aqua["Rising Water (Aquaphobia)<br/>StartVr2 + MoreHeight1"]
    Fade -->|"Index 3"| Acro["High Elevation (Acrophobia)<br/>StartVr3 + vrlook + ValChange"]

    Claus --> Ritual["TherapySessionRitual<br/>5.0s Start Settling -> Active Exposure"]
    Aqua --> Ritual
    Acro --> Ritual

    subgraph Session["Active Session Controls (Full User Agency)"]
        Ritual --> Audio["TherapyAudioManager + TherapyCaptionUI<br/>Low-pass acoustics + lower-FOV captions"]
        Ritual --> Pause["VRInGamePauseMenu<br/>Menu / Y / B / Esc / P"]
        Ritual --> Beacon["VREmergencyExitBeacon<br/>Click-activated safe exit"]
    end

    Ritual -->|"Clamp reached (>20s)"| Closure["End Summary Review Card<br/>Restart or Return to Menu"]
    Beacon -->|"Immediate Exit"| Persist["PatientSessionManager<br/>Local session_history.json"]
    Pause -->|"Return to Menu"| Persist
    Closure --> Persist
    Persist --> Menu
```

> [!NOTE]
> [`VRComfortVignette.cs`](Assets/Scripts/VR/VRComfortVignette.cs) intentionally leaves peripheral darkening disabled (`SetMotionActive` is a no-op) so users keep full visual brightness during locomotion and elevation.

---

<a id="quickstart"></a>
## Quickstart

### Prerequisites
- **Static & Test Verification (Executed Locally):** Python `>=3.11` and [`uv`](https://docs.astral.sh/uv/) (`0.11.20` tested).
- **Unity Runtime & Headset Builds (Not Executed Locally):** Unity Editor `2022.3.40f1 LTS` with Android Build Support (Meta Quest / Pico) or Windows Build Support (PCVR OpenXR `1.8.2`, XR Interaction Toolkit `2.5.4`, XR Management `4.4.1`).

Run the local verification suite in any clean checkout:

```powershell
uv sync --locked
uv run python tools/kanso_verify.py --help
uv run python tools/kanso_verify.py
uv run pytest -v
uv run ruff check .
```

> [!IMPORTANT]
> Unity `2022.3.40f1` Editor is not installed on the verification host used for this release, so Unity C# compilation, scene lighting bakes, and OpenXR headset PlayMode are **unverified** on this machine. Follow [`PLAYTEST_SCRIPT.md`](PLAYTEST_SCRIPT.md) when opening the project in Unity Editor.

---

<a id="usage"></a>
## Usage & Sample I/O

### 1. Static Verification CLI (`tools/kanso_verify.py`)
Verify XR package pins, scene GUID alignment, `ThemeTokens.cs` contrast ratios, clinical bounds, zero external network calls, and synthetic session schema:

<details>
<summary>Real captured output from <code>uv run python tools/kanso_verify.py</code></summary>

```text
Kanso VR Static Verification: PASS
  OpenXR: 1.8.2 | Analytics module: False | External C# calls: 0
  Build scenes: 4 | Tracked GUIDs: 370 | Orphan .meta: 0 | Pending .meta: 16
  Contrast (TextPrimary/Panel): 14.7:1 | TextSecondary/Panel: 6.14:1
  Bounds: Claus=+/-2.85m | Aqua<=1.75m | Acro=32.0..360.0m
```

</details>

### 2. Local Session Persistence Schema (`samples/session_history.sample.json`)
At runtime, [`PatientSessionManager.cs`](Assets/Scripts/Core/PatientSessionManager.cs) writes session summaries locally to `Application.persistentDataPath/PersonStats/session_history.json`. A synthetic 3-record example lives at [`samples/session_history.sample.json`](samples/session_history.sample.json):

```json
{
  "date": "2026-10-28",
  "time": "09:36:45",
  "phobiaType": "Acrophobia",
  "elapsedSeconds": 195.8,
  "durationFormatted": "3m 15s",
  "parametersSummary": "WaitTime: 4.5s, FocusTime: 0.6s, PeakAltitude: 360.0m",
  "completed": true,
  "peakMetric": 360.0
}
```

### 3. Desktop Fallback Controls (Inside Unity Play Mode — *unverified locally*)
- **Move / Strafe:** <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> or Arrow keys
- **Look / Pitch (Acrophobia ascent at `30°–85°`):** Left/Right mouse drag or <kbd>↑</kbd> / <kbd>↓</kbd>
- **Snap / Smooth Turn:** <kbd>Q</kbd> / <kbd>E</kbd>
- **Recenter View & Seated Offset:** <kbd>R</kbd> (or Right Thumbstick Click on XR controllers)
- **Pause / Skip Start Settling:** <kbd>Esc</kbd> or <kbd>P</kbd> to pause; <kbd>Space</kbd> / <kbd>Enter</kbd> to begin early

---

<a id="configuration"></a>
## Configuration

Kanso VR requires **zero** API keys or cloud credentials (see [`.env.example`](.env.example)). Runtime parameters live in [`TherapySettingsManager.cs`](Assets/Scripts/Core/TherapySettingsManager.cs) and persist via Unity `PlayerPrefs`:

| Setting / Field | Default (`Standard`) | Range / Presets | Source |
| :--- | :--- | :--- | :--- |
| `clausSpeed` | `0.05` u/s | `0.025` (Gentle) · `0.05` · `0.08` (Intense) | `TherapySettingsManager.cs` |
| `aquaWaterSpeed` | `0.06` u/s | `0.03` (Gentle) · `0.06` · `0.09` (Intense) | `TherapySettingsManager.cs` |
| `acroWaitTime` | `4.5` s (awake `4.0` s) | `7.0` s (Gentle) · `4.5` s · `2.5` s (Intense) | `TherapySettingsManager.cs` |
| `acroStillFocusTime` | `0.6` s | `0.9` s (Gentle) · `0.6` s · `0.4` s (Intense) | `TherapySettingsManager.cs` |
| `snapTurnAngle` | `45°` (`snapTurn=true`) | `15°` – `90°` | `TherapySettingsManager.cs` |
| `seatedHeightOffset` | `0.35` m (`seatedMode=false`) | Applied on `RecenterView()` | `VRPlayerRig.cs` |
| `msaaLevel` | `2` (`2x Standard`) | `2` or `4` (`4x Crisp`) | `TherapySettingsManager.cs` |
| `masterVolume` / `ambienceVolume` | `0.90` / `0.75` | `0.0` – `1.0` | `TherapyAudioManager.cs` |

---

<a id="file-tree"></a>
## Repository Structure

```text
kanso-vr/
├── Assets/
│   ├── Menu/                   # Menu.unity (Index 0), mainmenu.cs, StartVr3.cs, neutralized FOLLOW.cs
│   ├── Room/                   # Claustrophobia scene (Index 1), StartVr.cs, xposmove.cs, xnegmove.cs
│   ├── Snowconesolid Assets/   # Aquaphobia island scene (Index 2)
│   ├── Geopipe/                # Acrophobia city scene (Index 3)
│   ├── Resources/Audio/        # ambient_meditation.ogg, room_ventilation.ogg, ocean_waves.ogg, wind_altitude.ogg
│   ├── Scripts/
│   │   ├── Core/               # ThemeTokens.cs, TherapySettingsManager.cs, TherapyAudioManager.cs, PatientSessionManager.cs
│   │   └── VR/                 # VRPlayerRig.cs, TherapySessionRitual.cs, VREmergencyExitBeacon.cs, VRFadeManager.cs, ...
│   ├── MoreHeight1.cs          # Sinusoidal water elevation & MAX_WATER_Y (1.75m) ceiling
│   ├── StartVr2.cs             # Aquaphobia lifecycle controller
│   ├── ValChange.cs            # Acrophobia telemetry tracker
│   └── vrlook.cs               # Critically damped hoverboard kinematics (32.0m .. 360.0m)
├── Packages/manifest.json      # Pinned Unity 2022.3 LTS + OpenXR 1.8.2 + XRI 2.5.4 (no analytics)
├── ProjectSettings/            # EditorBuildSettings.asset, ProjectVersion.txt (2022.3.40f1), ProjectSettings.asset
├── docs/assets/                # Verified T1/T2/T3 visual assets for README and social preview
├── samples/                    # Synthetic session_history.sample.json
├── tests/                      # pytest suite (test_kanso_verify.py)
├── tools/                      # Static & clinical invariant verifier (kanso_verify.py)
└── pyproject.toml / uv.lock    # Pinned verification toolchain
```

---

<a id="testing"></a>
## Testing & Verification

Every Python check below was executed in a clean temporary copy with a fresh `.venv` created by `uv sync --locked`:

- `uv run python tools/kanso_verify.py` — **PASS** (`OpenXR 1.8.2`, `unityanalytics_present: False`, `4` build scenes verified, `370` `.meta` GUIDs verified, `0` orphan `.meta`, `0` external C# calls, contrast `14.7:1` / `6.14:1`, bounds verified; notes `16` scripts in `Assets/Scripts/` pending `.meta` generation on first Unity Editor import).
- `uv run pytest -v` — **6 passed** (`test_contrast_ratio_matches_wcag_formula`, `test_verify_repo_passes_on_real_project`, `test_boundary_missing_root_fails_cleanly`, `test_detects_analytics_module_leak`, `test_detects_invalid_sample_history`, `test_cli_help_and_json_output`).
- `uv run ruff check .` and `uv run ruff format --check .` — **0 errors** across all 20 Python files.
- **Unity Build & Headset PlayMode:** **unverified locally** (requires Unity `2022.3.40f1` Editor).

<div align="center">
<img alt="Terminal capture showing clean execution of tools/kanso_verify.py, pytest 6 passed, and ruff check passing" src="docs/assets/cli-verify.png" width="840">
<br/>
<sub><strong>Verification capture (T1 real run):</strong> output of <code>tools/kanso_verify.py</code>, <code>pytest</code>, and <code>ruff</code> rendered from actual command execution.</sub>
</div>

---

<a id="roadmap"></a>
## Honest Roadmap

- [x] Migrate prototype from Google Cardboard/Daydream to Unity `2022.3.40f1` LTS + OpenXR `1.8.2`
- [x] Unify UI under Forest Mineral & Sage (`ThemeTokens.cs`) and neutralize external links (`FOLLOW.cs`)
- [x] Remove `com.unity.modules.unityanalytics` from `Packages/manifest.json` and add automated static/privacy verification (`tools/kanso_verify.py`)
- [ ] Open in Unity `2022.3.40f1` Editor to generate `.meta` files for the 16 runtime scripts under `Assets/Scripts/`
- [ ] Add Unity Test Framework (`com.unity.test-framework` `1.1.33`) EditMode/PlayMode C# tests inside `Assets/Tests/`
- [ ] Run full 20-minute physical headset QA pass per [`PLAYTEST_SCRIPT.md`](PLAYTEST_SCRIPT.md) on Meta Quest 3 and PCVR

---

<a id="docs"></a>
## Stack & Documentation

- **Engine & XR:** Unity `2022.3.40f1` LTS · OpenXR `1.8.2` · XR Interaction Toolkit `2.5.4` · Input System `1.7.0` · TextMeshPro `3.0.9`
- **Verification Tooling:** Python `>=3.11` · `uv` · `pytest` · `ruff`
- **Project Docs:** [`BRAND_IDENTITY.md`](BRAND_IDENTITY.md) · [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md) · [`ACCESSIBILITY.md`](ACCESSIBILITY.md) · [`TONE_OF_VOICE.md`](TONE_OF_VOICE.md) · [`PLAYTEST_SCRIPT.md`](PLAYTEST_SCRIPT.md) · [`EXPERIENCE_AUDIT.md`](EXPERIENCE_AUDIT.md) · [`THIRD_PARTY_ASSETS.md`](THIRD_PARTY_ASSETS.md) · [`CHANGELOG.md`](CHANGELOG.md) · [`CITATION.cff`](CITATION.cff)

---

## Contributing, Security & License

- See [`CONTRIBUTING.md`](CONTRIBUTING.md) for verification commands, copy guidelines, and PR checks.
- See [`SECURITY.md`](SECURITY.md) for offline privacy guarantees and vulnerability reporting.
- Released under the **[MIT License](LICENSE)** (`Copyright (c) 2026 Husain Saifee and Contributors`).

<details>
<summary>BibTeX Citation</summary>

```bibtex
@software{Saifee_Kanso_VR_2026,
  author = {Saifee, Husain},
  title = {{Kanso VR: An Accessibility-First, OpenXR Exposure Therapy Platform}},
  year = {2026},
  url = {https://github.com/husain-saifee/kanso-vr},
  version = {2.0.0}
}
```

</details>
