"""Verify project plumbing only; this does not run the research simulation."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
import tomllib
import uuid

import matplotlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    config_path = ROOT / "configs" / "baseline.toml"
    config = tomllib.loads(config_path.read_text())
    # A simple numerical identity verifies NumPy's linear-algebra installation.
    values = np.linalg.eigvalsh(np.diag([1.0, 2.0, 3.0]))
    np.testing.assert_allclose(values, [1.0, 2.0, 3.0])
    assert config["design"]["factors"] == 3
    receipt = {
        "kind": "environment-check-not-simulation",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "executable": sys.executable,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        "config": config,
        "linear_algebra_check": "passed",
    }
    destination = ROOT / "raw-results" / "environment"
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"{uuid.uuid4().hex}.json"
    with path.open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(f"Environment check passed. Receipt: {path}")


if __name__ == "__main__":
    main()
