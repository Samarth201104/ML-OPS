# MLOps Technical Assessment

## Objective

This project implements a minimal MLOps-style batch processing pipeline that:

* Loads configuration from a YAML file
* Reads OHLCV market data from a CSV file
* Computes a rolling mean on the `close` price
* Generates binary trading signals
* Produces structured metrics in JSON format
* Produces detailed execution logs
* Runs locally and inside Docker
* Supports reproducible execution through configuration and seed management

---

## Features

* Configuration-driven execution
* Input validation and error handling
* Deterministic runs using a fixed seed
* Rolling mean feature engineering
* Binary signal generation
* Structured metrics reporting
* Detailed logging for observability
* Dockerized deployment

---

## Project Structure

```text
.
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
└── run.log
```

---

## Configuration

The application loads configuration from `config.yaml`.

Example:

```yaml
seed: 42
window: 5
version: "v1"
```

### Parameters

| Parameter | Description                     |
| --------- | ------------------------------- |
| seed      | Random seed for reproducibility |
| window    | Rolling mean window size        |
| version   | Pipeline version identifier     |

---

## Local Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Local Run

Execute:

```bash
python run.py \
--input data.csv \
--config config.yaml \
--output metrics.json \
--log-file run.log
```

---

## Docker Build

Build the Docker image:

```bash
docker build -t mlops-task .
```

---

## Docker Run

Run the container:

```bash
docker run --rm mlops-task
```

---

## Signal Logic

Rolling mean is computed using the configured window size:

```python
rolling_mean = close.rolling(window=window).mean()
```

Signal generation:

```python
signal = 1 if close > rolling_mean else 0
```

Where:

* Signal = 1 → Close price is above rolling mean
* Signal = 0 → Close price is below or equal to rolling mean

---

## Metrics Output

Successful execution generates a `metrics.json` file.

Example:

```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4989,
  "latency_ms": 36,
  "seed": 42,
  "status": "success"
}
```

### Metrics Description

| Metric         | Description                          |
| -------------- | ------------------------------------ |
| rows_processed | Total rows processed                 |
| signal_rate    | Mean value of generated signals      |
| latency_ms     | Total execution time in milliseconds |
| seed           | Random seed used                     |
| status         | Execution status                     |

---

## Error Handling

The application handles the following failure scenarios:

* Missing input file
* Empty CSV file
* Invalid CSV format
* Missing `close` column
* Invalid configuration structure
* Missing required configuration fields
* Invalid window values

Example error output:

```json
{
  "version": "v1",
  "status": "error",
  "error_message": "Missing required column: close"
}
```

The metrics file is generated for both successful and failed executions.

---

## Logging

Execution details are recorded in `run.log`.

Example log output:

```text
Job started
Config validated
Rows loaded: 10000
Computing rolling mean
Generating signals
Metrics generated
Job completed successfully
```

---

## Reproducibility

The pipeline supports deterministic execution through configuration-controlled parameters.

```python
np.random.seed(seed)
```

Using the same:

* Dataset
* Configuration
* Seed

will produce consistent results across runs.

---

## Requirements

```text
pandas==2.2.2
numpy==1.26.4
PyYAML==6.0.2
```

---

## Author

Samarth More

Machine Learning / MLOps Technical Assessment Submission
