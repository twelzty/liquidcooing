import pandas as pd
import torch
from botorch.acquisition.multi_objective.monte_carlo import qExpectedHypervolumeImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import ModelListGP, SingleTaskGP
from botorch.models.transforms.outcome import Standardize
from botorch.optim import optimize_acqf
from botorch.sampling.normal import SobolQMCNormalSampler
from botorch.utils.multi_objective.box_decompositions import NondominatedPartitioning
from gpytorch.mlls import ExactMarginalLogLikelihood
from src.config import get_objectives, get_parameter_bounds
from src.data import load_training_data

def propose_batch(config, data_path, batch_size=None):
    names, lower, upper = get_parameter_bounds(config)
    objective_names, signs = get_objectives(config)
    data = load_training_data(data_path, names, objective_names)
    settings = config.get("active_learning", {})
    q = int(batch_size or settings.get("batch_size", 2))
    if q < 1:
        raise ValueError("batch_size must be positive.")
    torch.set_default_dtype(torch.double)
    lo, hi = torch.tensor(lower), torch.tensor(upper)
    x_raw = torch.tensor(data[names].to_numpy(dtype=float))
    train_x = (x_raw - lo) / (hi - lo)
    y_raw = torch.tensor(data[objective_names].to_numpy(dtype=float))
    train_y = y_raw * torch.tensor(signs)

    models = []
    for j in range(len(objective_names)):
        model = SingleTaskGP(train_x, train_y[:, j:j+1], outcome_transform=Standardize(m=1))
        mll = ExactMarginalLogLikelihood(model.likelihood, model)
        fit_gpytorch_mll(mll)
        models.append(model)
    model = ModelListGP(*models).eval()

    ranges = (train_y.max(0).values - train_y.min(0).values).clamp_min(1e-8)
    ref = train_y.min(0).values - float(settings.get("reference_point_margin_fraction", 0.10)) * ranges
    partitioning = NondominatedPartitioning(ref_point=ref, Y=train_y)
    sampler = SobolQMCNormalSampler(sample_shape=torch.Size([int(settings.get("mc_samples", 128))]))
    acquisition = qExpectedHypervolumeImprovement(
        model=model, ref_point=ref.tolist(), partitioning=partitioning, sampler=sampler
    )
    bounds = torch.stack([torch.zeros(len(names)), torch.ones(len(names))])
    candidates, value = optimize_acqf(
        acquisition, bounds=bounds, q=q,
        num_restarts=int(settings.get("num_restarts", 10)),
        raw_samples=int(settings.get("raw_samples", 256)),
        options={"batch_limit": 5, "maxiter": int(settings.get("max_iterations", 200))}
    )
    physical = lo + candidates.detach().cpu() * (hi - lo)
    result = pd.DataFrame(physical.numpy(), columns=names)
    first = len(data) + 1
    result.insert(0, "case_id", [f"AL-{first+i:03d}" for i in range(q)])
    result["batch_ehvi"] = float(value.detach().cpu())
    return result, float(value.detach().cpu())
