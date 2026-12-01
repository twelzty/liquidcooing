import pandas as pd
from scipy.stats import qmc

def latin_hypercube_design(parameter_names, lower, upper, n_samples, seed=42):
    if n_samples < 1 or not parameter_names or not (len(parameter_names) == len(lower) == len(upper)):
        raise ValueError("Invalid sample count or parameter bounds.")
    sampler = qmc.LatinHypercube(d=len(parameter_names), seed=seed)
    points = qmc.scale(sampler.random(n=n_samples), lower, upper)
    frame = pd.DataFrame(points, columns=parameter_names)
    frame.insert(0, "case_id", [f"INIT-{i:03d}" for i in range(1, n_samples + 1)])
    return frame
