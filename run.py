import argparse
import logging
import json
import time
import os
import sys

import pandas as pd
import numpy as np
import yaml


def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError("Config file not found")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    required_keys = ["seed", "window", "version"]
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    return config


def load_data(input_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError("Input CSV not found")

    try:
        df = pd.read_csv(input_path)
    except Exception:
        raise ValueError("Invalid CSV format")

    if df.empty:
        raise ValueError("CSV file is empty")

    if "close" not in df.columns:
        raise ValueError("Missing 'close' column")

    return df


def compute_signals(df, window):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
    return df


def compute_metrics(df, start_time, version, seed):
    latency_ms = int((time.time() - start_time) * 1000)
    signal_rate = df["signal"].mean()

    metrics = {
        "version": version,
        "rows_processed": len(df),
        "metric": "signal_rate",
        "value": round(float(signal_rate), 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    return metrics


def write_json(output_path, data):
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logging(args.log_file)
    start_time = time.time()

    try:
        logging.info("Job started")

        config = load_config(args.config)
        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        np.random.seed(seed)

        df = load_data(args.input)
        logging.info(f"Rows loaded: {len(df)}")

        logging.info("Computing rolling mean")
        df = compute_signals(df, window)

        logging.info("Generating signals")

        metrics = compute_metrics(df, start_time, version, seed)

        logging.info(f"Metrics: {metrics}")

        write_json(args.output, metrics)

        logging.info("Job completed successfully")

        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        logging.error(f"Error occurred: {str(e)}")

        error_output = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        write_json(args.output, error_output)

        print(json.dumps(error_output, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()