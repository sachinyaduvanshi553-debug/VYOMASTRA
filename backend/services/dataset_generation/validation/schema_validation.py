"""Dataset schema validation."""
from typing import List, Tuple
import pandas as pd
from ..schemas.flight_sample import FlightDatasetSample


def validate_dataset_schema(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    required_cols = list(FlightDatasetSample.model_fields.keys())
    missing = [c for c in required_cols if c not in df.columns]
    return len(missing) == 0, missing
