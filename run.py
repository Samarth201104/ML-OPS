import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def write_error_metrics(output_file, version, message):
    metrics = {
        "version": version,
        "status": "error",
        "error_message": message,
    }

    with open(output_file, "w") as f:
        json.dump(metrics, f, indent=2)

    print(json.dumps(metrics, indent=2))


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError("Config file not found")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure")

    required = ["seed", "window", "version"]

    for field in required:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    if not isinstance(config["seed"], int):
        raise ValueError("seed must be an integer")

    if not isinstance(config["window"], int):
        raise ValueError("window must be an integer")

    if config["window"] <= 0:
        raise ValueError("window must be greater than 0")

    return config


def load_dataset(input_file):
    if not os.path.exists(input_file):
        raise FileNotFoundError("Input file not found")

    if os.path.getsize(input_file) == 0:
        raise ValueError("Input CSV is empty")

    try:
        df = pd.read_csv(input_file)
    except Exception:
        raise ValueError("Invalid CSV format")

    # Handle quoted CSV format
    if len(df.columns) == 1:
        raw = pd.read_csv(input_file, header=None)

        split_df = raw.iloc[:, 0].str.split(",", expand=True)

        split_df.columns = (
            split_df.iloc[0]
            .astype(str)
            .str.strip()
        )

        df = (
            split_df.iloc[1:]
            .reset_index(drop=True)
            .copy()
        )

    df.columns = (
        pd.Index(df.columns)
        .astype(str)
        .str.strip()
    )

    if df.empty:
        raise ValueError("Dataset is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    df.loc[:, "close"] = pd.to_numeric(
        df["close"],
        errors="coerce"
    )

    if df["close"].isna().all():
        raise ValueError(
            "Close column contains invalid values"
        )

    return df


def compute_signals(df, window):
    logging.info("Computing rolling mean")

    df = df.copy()

    df["rolling_mean"] = (
        df["close"]
        .rolling(window=window)
        .mean()
    )

    logging.info("Generating signals")

    df["signal"] = np.where(
        df["close"] > df["rolling_mean"],
        1,
        0
    )

    return df


def generate_metrics(df, config, latency_ms):
    return {
        "version": config["version"],
        "rows_processed": int(len(df)),
        "metric": "signal_rate",
        "value": round(float(df["signal"].mean()), 4),
        "latency_ms": int(latency_ms),
        "seed": int(config["seed"]),
        "status": "success",
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)

    logging.info("Job started")

    version = "v1"

    start_time = time.time()

    try:
        config = load_config(args.config)

        version = config["version"]

        logging.info(
            f"Config validated | "
            f"seed={config['seed']} "
            f"window={config['window']} "
            f"version={config['version']}"
        )

        np.random.seed(config["seed"])

        df = load_dataset(args.input)

        logging.info(f"Rows loaded: {len(df)}")

        df = compute_signals(
            df,
            config["window"]
        )

        latency_ms = (
            time.time() - start_time
        ) * 1000

        metrics = generate_metrics(
            df,
            config,
            latency_ms
        )

        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(
            f"Metrics generated: {metrics}"
        )

        logging.info(
            "Job completed successfully"
        )

        print(json.dumps(metrics, indent=2))

        sys.exit(0)

    except Exception as e:
        logging.exception(str(e))

        write_error_metrics(
            args.output,
            version,
            str(e)
        )

        sys.exit(1)


if __name__ == "__main__":
    main()