# VYOMASTRA — Phase 7: Scenario Generation

## Controlled Educational Categories (`VYM-EDU-1`)
- `NOMINAL`: Reference launch from SDSC Sriharikota (`86°` elevation, `150 kg` payload).
- `VARIED_ATTITUDE`: Elevation `76°–89°`, azimuth `±25°`.
- `VARIED_ANGULAR_RATE`: Initial attitude perturbations within `80°–88.5°`.
- `VARIED_LAUNCH_SITE`: SDSC Sriharikota, Cape Canaveral, CSG Kourou, Vandenberg.
- `VARIED_WIND`: Horizontal ENU wind `u ∈ [-20, 20] m/s`, `v ∈ [-15, 15] m/s`.
- `VARIED_MASS`: Payload `80–240 kg`.
- `VARIED_DURATION` / `VARIED_SAMPLING` / `PERTURBED_OFF_NOMINAL` (explicitly labelled).

Every scenario uses `numpy.random.default_rng(dataset_seed)` for deterministic reproducibility.
