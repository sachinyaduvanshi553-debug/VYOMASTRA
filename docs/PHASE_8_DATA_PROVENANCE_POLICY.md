# VYOMASTRA — Phase 8 Data Provenance Policy

- **Eligible for Real-World Training**: `REAL_MEASURED`, `REAL_PUBLISHED`, `VIDEO_EXTRACTED` (with quality flag), `REAL_DERIVED`.
- **Excluded from Real-World Training**: `SYNTHETIC_SIMULATED`, `SIMULATOR_RECONSTRUCTED`, `UNKNOWN_PROVENANCE`.
- Raw downloaded archives in `data/real/raw/` are never overwritten during cleaning.
