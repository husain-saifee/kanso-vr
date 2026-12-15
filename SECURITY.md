# Security & Privacy Policy

## Privacy Architecture

Kanso VR is engineered as an offline-first virtual reality exposure platform:

- **Zero Telemetry & Network Calls:** `Packages/manifest.json` excludes `com.unity.modules.unityanalytics`, `ProjectSettings/ProjectSettings.asset` sets `submitAnalytics: 0`, and `Assets/Menu/FOLLOW.cs` disables all legacy external links.
- **Local-Only Persistence:** Session logs are written solely to the user's local device under `Application.persistentDataPath/PersonStats/session_history.json` (plus legacy tab-delimited text summaries via `PatientSessionManager.cs`).
- **No PII or PHI Collection:** Kanso VR does not prompt for, store, or transmit patient names, emails, addresses, or device telemetry.

## Reporting a Security or Patient-Safety Issue

If you discover a vulnerability, unexpected outbound network behavior, or a sensory/safety regression (such as sudden audio spikes, broken boundary clamping, or inaccessible emergency exits):

1. **Do not** disclose exploit details or private patient logs in a public issue.
2. Open a private security advisory on GitHub via the repository's **Security** tab (`husain-saifee/kanso-vr`), or contact the maintainer through GitHub (`@husain-saifee`) with:
   - Affected scene or C# file path (`Assets/...`)
   - Steps to reproduce (Unity `2022.3.40f1` desktop fallback or headset runtime)
   - Expected vs. observed safety behavior

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `2.0.x` (`main`) | Yes |
| `< 2.0.0` (legacy `DePhobia`) | No |
