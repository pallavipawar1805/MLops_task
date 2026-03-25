1)MLOps Batch Pipeline Task

2)Run Locally
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

3)Docker Build
docker build -t mlops-task .

4)Docker Run
docker run --rm mlops-task

5)Example Output
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.503,
  "latency_ms": 17,
  "seed": 42,
  "status": "success"
}