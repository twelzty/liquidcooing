from pathlib import Path
import numpy as np
import pandas as pd

def load_training_data(path, parameter_names, objective_names):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"{p} not found. Copy data/simulations_template.csv and enter CFD results.")
    frame = pd.read_csv(p)
    required = parameter_names + objective_names
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError("Missing CSV columns: " + ", ".join(missing))
    for c in required:
        frame[c] = pd.to_numeric(frame[c], errors="coerce")
    valid = frame.dropna(subset=required).copy()
    if len(valid) < 8:
        raise ValueError(f"Only {len(valid)} complete CFD rows. Gather more valid CFD data (recommended initial design: 30–36).")
    if not np.isfinite(valid[required].to_numpy(dtype=float)).all():
        raise ValueError("Training data contains non-finite values.")
    return valid.reset_index(drop=True)
