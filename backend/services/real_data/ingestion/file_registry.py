"""Raw file ingestion, SHA-256 checksum computation, and manifest registry."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import List
from ..schemas.provenance_schema import ProvenanceClass, ProvenanceRecord


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def register_raw_file(
    raw_path: Path,
    source_name: str,
    source_url: str,
    license_name: str,
    provenance_class: ProvenanceClass,
    manifest_dir: Path,
    flight_id: str | None = None,
) -> ProvenanceRecord:
    manifest_dir.mkdir(parents=True, exist_ok=True)
    rec = ProvenanceRecord(
        source_name=source_name,
        source_url=source_url,
        license=license_name,
        provenance_class=provenance_class,
        download_timestamp_utc=datetime.now(timezone.utc).isoformat(),
        sha256_checksum=compute_sha256(raw_path),
        file_size_bytes=raw_path.stat().st_size,
        original_filename=raw_path.name,
        processing_status="RAW_PRESERVED",
        associated_flight_id=flight_id,
    )
    manifest_path = manifest_dir / f"{raw_path.stem}_manifest.json"
    manifest_path.write_text(rec.model_dump_json(indent=2), encoding="utf-8")
    return rec


def list_raw_manifests(manifest_dir: Path) -> List[ProvenanceRecord]:
    if not manifest_dir.exists():
        return []
    out: List[ProvenanceRecord] = []
    for p in sorted(manifest_dir.glob("*_manifest.json")):
        try:
            out.append(ProvenanceRecord.model_validate(json.loads(p.read_text(encoding="utf-8"))))
        except Exception:
            continue
    return out
