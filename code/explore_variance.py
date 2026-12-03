"""Illustrate time-varying specific-variance multipliers."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import uuid

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def variance_multipliers(common, individual, gamma, rho):
    if not np.isfinite(gamma) or gamma < 0:
        raise ValueError("gamma must be finite and nonnegative")
    if not np.isfinite(rho) or not 0 <= rho <= 1:
        raise ValueError("rho must be between zero and one")
    log_variance = gamma * (np.sqrt(rho) * common + np.sqrt(1 - rho) * individual) - gamma**2 / 2
    with np.errstate(over="raise", invalid="raise", under="raise"):
        return np.exp(log_variance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gamma", type=float, default=0.5)
    parser.add_argument("--rho", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--stocks", type=int, default=8)
    parser.add_argument("--dates", type=int, default=63)
    args = parser.parse_args()
    if args.stocks < 1 or args.dates < 1 or args.seed < 0:
        parser.error("stocks and dates must be positive; seed must be nonnegative")
    rng = np.random.Generator(np.random.PCG64(args.seed))
    common = rng.standard_normal((1, args.dates))
    individual = rng.standard_normal((args.stocks, args.dates))
    values = variance_multipliers(common, individual, args.gamma, args.rho)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    output = ROOT / "raw-results" / "variance-exploration" / run_id
    output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(output / "draws.npz", common=common, individual=individual, variance_multiplier=values)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    days = np.arange(1, args.dates + 1)
    for index in range(min(args.stocks, 8)):
        axes[0].plot(days, values[index], label=f"Stock {index + 1}", alpha=0.8)
    axes[0].set(xlabel="Date index", ylabel="Specific variance multiplier", title="One line per stock (up to eight shown)")
    axes[0].legend(fontsize=7, ncol=2)
    im = axes[1].imshow(values, aspect="auto", origin="lower", extent=[0.5, args.dates + 0.5, 0.5, args.stocks + 0.5])
    axes[1].set(xlabel="Date index", ylabel="Stock index", title="All stocks and dates")
    fig.colorbar(im, ax=axes[1], label="Specific variance multiplier")
    fig.suptitle(f"Illustration only | gamma={args.gamma}, rho={args.rho}, seed={args.seed}")
    figures = ROOT / "figures" / "variance-exploration"
    figures.mkdir(parents=True, exist_ok=True)
    figure = figures / f"{run_id}.png"
    fig.savefig(figure, dpi=150)
    plt.close(fig)
    # The source hash identifies the script even before its first commit.
    revision = None
    if (ROOT / ".git").exists() and shutil.which("git"):
        revision = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    source = Path(__file__).resolve()
    manifest = {
        "kind": "variance-formula-illustration",
        "run_id": run_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "parameters": vars(args),
        "random_generator": "PCG64",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "code_revision": revision.stdout.strip() if revision and revision.returncode == 0 else None,
        "script_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "draws": (output / "draws.npz").relative_to(ROOT).as_posix(),
        "figure": figure.relative_to(ROOT).as_posix(),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Draws and manifest: {output}\nFigure: {figure}")


if __name__ == "__main__":
    main()
