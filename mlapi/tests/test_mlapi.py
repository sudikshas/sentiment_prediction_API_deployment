import pytest
from fastapi.testclient import TestClient
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend

#ss
# from fastapi_simple_redis_cache import FastAPICache
# from fastapi_simple_redis_cache.backends.inmemory import InMemoryBackend


from src.main import app


@pytest.fixture
def client():
    FastAPICache.init(InMemoryBackend())
    with TestClient(app) as c:
        yield c


def test_predict(client):
    data = {"text": ["I hate you.", "I love you."]}
    response = client.post(
        "/project/bulk-predict",
        json=data,
    )
    print(response.json())
    assert response.status_code == 200
    assert isinstance(response.json()["predictions"], list)
    assert isinstance(response.json()["predictions"][0], list)
    assert isinstance(response.json()["predictions"][0][0], dict)
    assert isinstance(response.json()["predictions"][1][0], dict)
    assert set(response.json()["predictions"][0][0].keys()) == {"label", "score"}
    assert set(response.json()["predictions"][0][1].keys()) == {"label", "score"}
    assert set(response.json()["predictions"][1][0].keys()) == {"label", "score"}
    assert set(response.json()["predictions"][1][1].keys()) == {"label", "score"}
    assert response.json()["predictions"][0][0]["label"] == "NEGATIVE"
    assert response.json()["predictions"][0][1]["label"] == "POSITIVE"
    assert response.json()["predictions"][1][0]["label"] == "POSITIVE"
    assert response.json()["predictions"][1][1]["label"] == "NEGATIVE"cd .

def test_health(client):
    """Test health endpoint"""
    response = client.get("/project/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_bulk_predict_single(client):
    """Test bulk predict with single text"""
    payload = {"text": ["This is a great movie!"]}
    response = client.post("/project/bulk-predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 1
    assert len(data["predictions"][0]) == 2
    assert "label" in data["predictions"][0][0]
    assert "score" in data["predictions"][0][0]
    assert data["predictions"][0][0]["label"] in ["POSITIVE", "NEGATIVE"]

def test_sentiment_scores_sum(client):
    """Test that sentiment scores sum to approximately 1.0"""
    payload = {"text": ["This is a test sentence."]}
    response = client.post("/project/bulk-predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    # Get the two sentiment scores
    scores = [pred["score"] for pred in data["predictions"][0]]
    total = sum(scores)
    
    # Should sum to approximately 1.0 (allowing for floating point precision)
    assert abs(total - 1.0) < 0.01

def test_bulk_predict_empty(client):
    """Test bulk predict with empty list"""
    payload = {"text": []}
    response = client.post("/project/bulk-predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 0

