# Changelog

All notable changes to **Kanso VR** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Static verification CLI (`tools/kanso_verify.py`) and pytest test suite (`tests/test_kanso_verify.py`) checking XR manifest pins, zero telemetry, scene GUIDs, WCAG 2.2 contrast ratios, and clinical boundary constants.
- Pinned Python verification toolchain (`pyproject.toml`, `uv.lock`).
- Synthetic sample session export (`samples/session_history.sample.json`) matching `PatientSessionManager.SessionRecord`.
- Repository hygiene and release files (`.gitattributes`, `.editorconfig`, `.env.example`, `CONTRIBUTING.md`, `SECURITY.md`, issue forms, PR template, `docs/assets/` visuals).

### Fixed
- Removed leftover `"com.unity.modules.unityanalytics": "1.0.0"` entry from `Packages/manifest.json` so package manifests match the zero-telemetry guarantee.
- Removed placeholder `0000-0000-0000-0000` ORCID field from `CITATION.cff`.
- Synchronized `ACCESSIBILITY.md` and `DESIGN_SYSTEM.md` with measured `ThemeTokens.cs` contrast ratios (`14.70:1` primary, `6.14:1` secondary) and actual `VREmergencyExitBeacon.cs` / `VRComfortVignette.cs` behavior.

## [2.0.0] - 2026-10-28

### Added
- **Forest Mineral & Sage Design System (`ThemeTokens.cs`):** Replaced earlier twilight violet/blue tokens with high-contrast earth charcoal (`#141614`), spruce moss (`#1E221E`), matcha sage (`#76936A`), and umber clay (`#AD6E60`).
- **Unified Sanctuary Portal (`mainmenu.cs`):** Consolidated submenus into one 3-tab world-space panel (`Enclosed Space`, `Rising Water`, `High Elevation`) with `Gentle` / `Standard` / `Deep` intensity presets and in-place views for `Session History` and `Comfort & Audio`.
- **Tactile & Spatial UX:** Added `VRSpatialReticle`, `VRTactileButton`, `VRSpringCanvas`, 350 ms audio pre-roll transitions in `VRFadeManager`, and critically damped vertical physics in `vrlook.cs`.

## [1.0.0] - 2026-10-24

### Added
- Rebranded prototype from DePhobia to **Kanso VR** with `BRAND_IDENTITY.md`, `ACCESSIBILITY.md`, `DESIGN_SYSTEM.md`, `TONE_OF_VOICE.md`, `PLAYTEST_SCRIPT.md`, `THIRD_PARTY_ASSETS.md`, and `CITATION.cff`.
- OpenXR `1.8.2` + XR Interaction Toolkit `2.5.4` player rig (`VRPlayerRig.cs`), click-activated `VREmergencyExitBeacon`, `TherapySessionRitual`, procedural 432 Hz `TherapyAudioManager`, and local JSON `PatientSessionManager`.
