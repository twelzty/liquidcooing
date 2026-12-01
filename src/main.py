import argparse
from pathlib import Path
from src.active_learning import propose_batch
from src.config import get_objectives, get_parameter_bounds, load_config
from src.data import load_training_data
from src.design import latin_hypercube_design

def initial(args):
    cfg = load_config(args.config); names, lo, hi = get_parameter_bounds(cfg)
    sampling = cfg.get("sampling", {})
    frame = latin_hypercube_design(names, lo, hi, args.n or sampling.get("n_initial", 32),
                                   args.seed if args.seed is not None else sampling.get("seed", 42))
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True); frame.to_csv(out, index=False)
    print(f"Wrote {len(frame)} initial designs to {out}")

def check(args):
    cfg = load_config(args.config); names, _, _ = get_parameter_bounds(cfg)
    objectives, _ = get_objectives(cfg)
    frame = load_training_data(args.data, names, objectives)
    print(f"Valid CFD rows: {len(frame)}")

def propose(args):
    cfg = load_config(args.config)
    frame, ehvi = propose_batch(cfg, args.data, args.batch_size)
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True); frame.to_csv(out, index=False)
    print(f"Wrote {len(frame)} candidate(s) to {out}; joint EHVI={ehvi:.6g}")
    print("Run CFD, verify convergence, then append results to the training CSV.")

def main():
    parser = argparse.ArgumentParser(description="Liquid cold plate GPR + EHVI active learning")
    parser.add_argument("--config", default="config.yaml")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("initial-design"); p.add_argument("--n", type=int); p.add_argument("--seed", type=int)
    p.add_argument("--out", default="data/initial_designs.csv"); p.set_defaults(func=initial)
    p = sub.add_parser("check-data"); p.add_argument("--data", default="data/simulations.csv"); p.set_defaults(func=check)
    p = sub.add_parser("propose"); p.add_argument("--data", default="data/simulations.csv")
    p.add_argument("--batch-size", type=int); p.add_argument("--out", default="data/proposed_round.csv"); p.set_defaults(func=propose)
    args = parser.parse_args(); args.func(args)

if __name__ == "__main__":
    main()
