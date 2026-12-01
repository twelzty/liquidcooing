from pathlib import Path
from typing import Any
import yaml

def load_config(path="config.yaml") -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    with p.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if not isinstance(config, dict):
        raise ValueError("config.yaml must contain a YAML mapping.")
    return config

def get_parameter_bounds(config):
    params = config.get("parameters", [])
    if not params:
        raise ValueError("No design parameters configured.")
    names, lower, upper = [], [], []
    for p in params:
        name, lo, hi = p.get("name"), p.get("min"), p.get("max")
        if not name:
            raise ValueError("Every parameter needs a name.")
        if lo is None or hi is None:
            raise ValueError(f"Set min/max for {name} in config.yaml before sampling.")
        lo, hi = float(lo), float(hi)
        if not lo < hi:
            raise ValueError(f"{name}: min must be smaller than max.")
        names.append(str(name)); lower.append(lo); upper.append(hi)
    if len(set(names)) != len(names):
        raise ValueError("Parameter names must be unique.")
    return names, lower, upper

def get_objectives(config):
    objectives = config.get("objectives", [])
    if len(objectives) < 2:
        raise ValueError("At least two objectives are required.")
    names, signs = [], []
    for o in objectives:
        name = o.get("name")
        direction = str(o.get("direction", "minimize")).lower()
        if not name or direction not in {"minimize", "maximize"}:
            raise ValueError("Each objective needs a name and minimize/maximize direction.")
        names.append(str(name)); signs.append(-1.0 if direction == "minimize" else 1.0)
    if len(set(names)) != len(names):
        raise ValueError("Objective names must be unique.")
    return names, signs
