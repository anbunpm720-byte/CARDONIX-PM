"""Export the recorded initial snapshot and order series for the static website."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with np.load(args.data / "experiment_001.npz") as snapshots:
        payload = {"position": snapshots["initial_position"].tolist(),
                   "box": snapshots["initial_box"].tolist()}
    frame = pd.read_csv(args.data / "experiment_001.csv")
    payload["order"] = frame[["step", "psi6"]].values.tolist()
    with args.output.open("x", encoding="utf-8") as out:
        out.write("const CARDONIX_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
