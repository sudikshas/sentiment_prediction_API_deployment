# End-to-End ML Sentiment Analysis API

> Production-grade NLP API deployed on AWS EKS with Redis caching,
> Kubernetes auto-scaling, and load testing via k6.

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116-green)](https://fastapi.tiangolo.com)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-EKS-orange)](https://aws.amazon.com/eks/)
[![Redis](https://img.shields.io/badge/Cache-Redis-red)](https://redis.io)
[![HuggingFace](https://img.shields.io/badge/Model-DistilBERT-yellow)](https://huggingface.co)

## Overview

This project demonstrates the complete lifecycle of deploying a machine learning
model as a production API — from fine-tuned transformer model to cloud-native
microservice. It goes beyond Jupyter notebooks to address real engineering
concerns: latency, caching, auto-scaling, reliability, and observability.

**Live endpoint (during course):** `https://ssarvepalli.mids255.com/project/bulk-predict`

---

## Architecture

```
User Request
     │
     ▼
Istio Gateway (ssarvepalli.mids255.com)
     │
     ├── /lab/*   ──► Lab FastAPI Service (Housing Price Prediction)
     │
     └── /project/* ──► Project FastAPI Service (Sentiment Analysis)
                              │
                    ┌─────────┴──────────┐
                    │                    │
               Redis Cache          DistilBERT
               (95% hit rate)      (CPU Inference)
```

**Infrastructure:**
- **AWS EKS** — Managed Kubernetes cluster
- **AWS ECR** — Container registry
- **Istio** — Service mesh + traffic routing
- **Redis** — Response caching
- **Grafana** — Real-time monitoring

---

## The Model

**DistilBERT fine-tuned on SST-2** ([winegarj/distilbert-base-uncased-finetuned-sst2](https://huggingface.co/winegarj/distilbert-base-uncased-finetuned-sst2))

- **Architecture:** DistilBERT (66M parameters, 40% smaller than BERT-base)
- **Task:** Binary sentiment classification (POSITIVE / NEGATIVE)
- **Training data:** Stanford Sentiment Treebank v2 (SST-2, part of GLUE benchmark)
- **Training:** 5 epochs, batch size 512, on 2× NVIDIA A4000 GPUs (~5 min)
- **Max sequence length:** 512 tokens

---

## API

### `POST /project/bulk-predict`

**Request:**
```json
{
  "text": ["I love this product!", "Absolutely terrible experience."]
}
```

**Response:**
```json
{
  "predictions": [
    [
      {"label": "POSITIVE", "score": 0.9987},
      {"label": "NEGATIVE", "score": 0.0013}
    ],
    [
      {"label": "NEGATIVE", "score": 0.9965},
      {"label": "POSITIVE", "score": 0.0035}
    ]
  ]
}
```

### `GET /project/health`

Returns `{"status": "healthy"}` — excluded from Redis caching.

---

## Key Engineering Decisions

| Decision | Why |
|----------|-----|
| Model baked into Docker image | Avoids 500 MB download on every new pod during scaling — critical for HPA responsiveness |
| `ThreadPoolExecutor` + `run_in_executor` | DistilBERT inference is CPU-bound and synchronous; this prevents blocking FastAPI's async event loop |
| Redis middleware caching | Protects the model from redundant computation; achieved ≥95% cache hit rate under load |
| Multi-stage Docker build | Separates build dependencies (Poetry, compilers) from runtime, minimizing final image size |
| Init containers for Redis | Guarantees Redis is reachable before the FastAPI app starts, preventing startup crashes |
| HPA: 1 → 40 replicas at 50% CPU | Allows aggressive scaling for CPU-bound inference workloads |

---

## Performance

Load tested with [k6](https://k6.io/) — 10 virtual users, 7-minute sustained load:

| Metric | SLA | Result |
|--------|-----|--------|
| p(99) latency | < 2,000ms | ✅ Achieved |
| Throughput | ≥ 10 req/s | ✅ Achieved |
| Cache hit rate | ≥ 95% | ✅ Achieved |
| Error rate | 0% | ✅ Achieved |

```bash
k6 run -e NAMESPACE=${NAMESPACE} \
  --summary-trend-stats "min,avg,med,max,p(90),p(95),p(99),p(99.99)" \
  load.js
```

---

## Project Structure

```
mlapi/
├── src/
│   ├── main.py                  # FastAPI app, mounts /project and /lab
│   └── sentiment_predict.py     # DistilBERT inference, Redis middleware, routes
├── tests/
│   └── test_mlapi.py            # Pytest test suite
├── .k8s/
│   ├── base/                    # Kubernetes Deployments, Services
│   └── overlays/
│       ├── dev/                 # Minikube (LoadBalancer, local images)
│       └── prod/                # EKS (ECR images, HPA, VirtualService)
├── trainer/
│   └── train.py                 # Fine-tuning script (requires GPU)
├── Dockerfile                   # Multi-stage build
├── build-push.sh                # ECR login, build, tag, push
├── load.js                      # k6 load test script
└── pyproject.toml               # Poetry dependency management
```

---

## Local Development

### Prerequisites

- Python 3.13, Poetry, Docker, kubectl, Minikube

### Setup

```bash
# Clone and install dependencies
cd mlapi
poetry install

# Download the model (requires git-lfs)
git lfs install
git clone https://huggingface.co/winegarj/distilbert-base-uncased-finetuned-sst2

# Run locally
poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000

# Test the endpoint
curl -X POST http://localhost:8000/project/bulk-predict \
  -H "Content-Type: application/json" \
  -d '{"text": ["I love this!", "This is terrible."]}'
```

### Run Tests

```bash
poetry run pytest tests/ -v
```

### Deploy to Minikube

```bash
minikube start
docker build -t project:latest .
kubectl apply -k .k8s/overlays/dev
kubectl get pods
```

---

## Cloud Deployment (AWS EKS)

```bash
# Authenticate
aws sso login --profile ucberkeley-sso
aws eks update-kubeconfig --name datasci255-eks --profile ucberkeley-student

# Build and push to ECR
chmod +x build-push.sh
./build-push.sh

# Update image tag in .k8s/overlays/prod/kustomization.yaml, then:
kubectl apply -k .k8s/overlays/prod
kubectl get pods -n ssarvepalli
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| ML Framework | PyTorch, HuggingFace Transformers |
| API | FastAPI, Uvicorn, Pydantic |
| Caching | Redis, fastapi-simple-redis-cache |
| Containerization | Docker (multi-stage) |
| Orchestration | Kubernetes (AWS EKS) |
| Service Mesh | Istio |
| Registry | AWS ECR |
| IaC | Kustomize |
| Load Testing | k6 |
| Monitoring | Grafana, Prometheus |
| Dependency Mgmt | Poetry |
| Testing | Pytest |

---

## What I Learned

- **MLOps is mostly infrastructure engineering** — the model is 5% of the work; packaging, deployment, caching, and reliability are the rest
- **Async Python requires careful handling of CPU-bound work** — thread pools are essential when mixing sync ML libraries with async web frameworks
- **Cache strategy must be designed into the system from the start** — retrofitting caching later is painful; designing the cache key and exclusion rules upfront is cleaner
- **Kubernetes probe timing is model-size-dependent** — large models need generous startup probe thresholds or Kubernetes will restart healthy pods before they finish loading

---

## Related Work

This project was developed alongside **Lab 4** (California Housing Price Prediction API),
which runs concurrently on the same EKS cluster, demonstrating multi-service routing through
a single Istio VirtualService. Both services share a Redis instance and are independently
auto-scaled.
