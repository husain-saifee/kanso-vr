## Summary
<!-- Briefly describe what this PR changes and why. -->

## Verification
- [ ] `uv run python tools/kanso_verify.py` passes
- [ ] `uv run pytest` passes
- [ ] `uv run ruff check .` passes
- [ ] Tested in Unity `2022.3.40f1` (list scenes/devices tested, or mark `untested`)

## Clinical Safety & Privacy Checklist
- [ ] Zero telemetry, analytics, or outbound network calls introduced
- [ ] No red/flashing alerts, startle audio, or punitive countdowns
- [ ] Copy follows [TONE_OF_VOICE.md](TONE_OF_VOICE.md)
- [ ] Matching `.meta` files included for any Unity assets/scripts
