from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_health():
    with TestClient(app) as client:
        response = client.get("/lab/health")
        assert response.status_code == 200



def test_predict_basic():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 1,
            "AveRooms": 3,
            "AveBedrms": 3,
            "Population": 3,
            "AveOccup": 5,
            "Latitude": 1,
            "Longitude": 1,
        }
        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )
        assert response.status_code == 200
        assert isinstance(response.json()["prediction"], float)


def test_bulk_predict_basic():
    with TestClient(app) as lifespanned_client:
        data = {
            "houses": [
                {
                    "MedInc": 1,
                    "HouseAge": 1,
                    "AveRooms": 3,
                    "AveBedrms": 3,
                    "Population": 3,
                    "AveOccup": 5,
                    "Latitude": 1,
                    "Longitude": 1,
                },
                {
                    "MedInc": 0,
                    "HouseAge": 1,
                    "AveRooms": 3,
                    "AveBedrms": 3,
                    "Population": 3,
                    "AveOccup": 5,
                    "Latitude": 1,
                    "Longitude": 1,
                },
            ]
        }
        response = lifespanned_client.post(
            "/lab/bulk-predict",
            json=data,
        )
        assert response.status_code == 200
        assert isinstance(response.json()["predictions"], list)
        assert isinstance(response.json()["predictions"][0], float)
        assert isinstance(response.json()["predictions"][1], float)



#ss
def test_bulk_predict():
    """Test bulk prediction endpoint"""
    with TestClient(app) as lifespanned_client:
        data = {
            "houses": [
                {
                    "MedInc": 1.0,
                    "HouseAge": 21.0,
                    "AveRooms": 6.0,
                    "AveBedrms": 1.0,
                    "Population": 322.0,
                    "AveOccup": 2.5,
                    "Latitude": 37.88,
                    "Longitude": -122.23
                },
                {
                    "MedInc": 2.0,
                    "HouseAge": 15.0,
                    "AveRooms": 5.0,
                    "AveBedrms": 1.0,
                    "Population": 500.0,
                    "AveOccup": 3.0,
                    "Latitude": 37.85,
                    "Longitude": -122.25
                }
            ]
        }
        response = lifespanned_client.post("/lab/bulk-predict", json=data)
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert isinstance(data["predictions"], list)
        assert len(data["predictions"]) == 2
        assert all(isinstance(p, float) for p in data["predictions"])

        # assert response.status_code == 200
        # assert isinstance(response.json()["predictions"], list)
        # assert isinstance(response.json()["predictions"][0], float)
        # assert isinstance(response.json()["predictions"][1], float)

def test_bulk_predict_single_house():
    """Test bulk prediction with single house"""
    with TestClient(app) as lifespanned_client:
        data = {
            "houses": [
                {
                    "MedInc": 1.0,
                    "HouseAge": 21.0,
                    "AveRooms": 6.0,
                    "AveBedrms": 1.0,
                    "Population": 322.0,
                    "AveOccup": 2.5,
                    "Latitude": 37.88,
                    "Longitude": -122.23
                }
            ]
        }
        response = lifespanned_client.post("/lab/bulk-predict", json=data)
        assert response.status_code == 200
        data = response.json()
        assert len(data["predictions"]) == 1

def test_cache_working():
    """Test that caching is working (same input returns quickly)"""
    with TestClient(app) as client:
        data = {
            "houses": [
                {
                    "MedInc": 8.3252,
                    "HouseAge": 41.0,
                    "AveRooms": 6.984127,
                    "AveBedrms": 1.023810,
                    "Population": 322.0,
                    "AveOccup": 2.555556,
                    "Latitude": 37.88,
                    "Longitude": -122.23
                }
            ]
        }
        # First request
        response1 = client.post("/lab/bulk-predict", json=data)
        # Second request (should be cached through Redis)
        response2 = client.post("/lab/bulk-predict", json=data)
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response1.json() == response2.json()

########################## Test Redis connection and functionality
        #def test_set_and_get_value(redis_client):
            # """Tests Redis connection and functionality for setting and getting a value in Redis."""
            # key = "test_key"
            # value = "test_value"
            
            # redis_client.set(key, value)
            # retrieved_value = redis_client.get(key)
            
            # assert retrieved_value.decode('utf-8') == value
##########################

#Lab 1/2 pytests
def test_predict_endpoint_valid_input():
    """Test prediction endpoint with valid input"""
    with TestClient(app) as lifespanned_client:
        valid_input = {
            "MedInc": 8.3252,
            "HouseAge": 41.0,
            "AveRooms": 6.984,
            "AveBedrms": 1.024,
            "Population": 322.0,
            "AveOccup": 2.556,
            "Latitude": 37.88,
            "Longitude": -122.23
        }
        
        response = lifespanned_client.post("/lab/predict", json=valid_input)
        
        assert response.status_code == 200
        
        if response.status_code == 200:
            data = response.json()
            assert "prediction" in data
            assert isinstance(data["prediction"], (int, float))
        
def test_predict_endpoint_invalid_latitude():
    """Test prediction endpoint with invalid latitude"""
    with TestClient(app) as lifespanned_client:
        invalid_input = {
            "MedInc": 8.3252,
            "HouseAge": 41.0,
            "AveRooms": 6.984,
            "AveBedrms": 1.024,
            "Population": 322.0,
            "AveOccup": 2.556,
            "Latitude": 95.0,  # Invalid latitude > 90
            "Longitude": -122.23
        }
        
        response = lifespanned_client.post("/lab/predict", json=invalid_input)
        assert response.status_code == 422
        error_detail = response.json()["detail"]
        assert any("Invalid value for Latitude" in str(error) for error in error_detail)

def test_predict_endpoint_invalid_longitude():
    """Test prediction endpoint with invalid longitude"""
    with TestClient(app) as lifespanned_client:
        invalid_input = {
            "MedInc": 8.3252,
            "HouseAge": 41.0,
            "AveRooms": 6.984,
            "AveBedrms": 1.024,
            "Population": 322.0,
            "AveOccup": 2.556,
            "Latitude": 37.88,
            "Longitude": -185.0  # Invalid longitude < -180
        }
        
        response = lifespanned_client.post("/lab/predict", json=invalid_input)
        assert response.status_code == 422
        error_detail = response.json()["detail"]
        assert any("Invalid value for Longitude" in str(error) for error in error_detail)

def test_predict_endpoint_missing_fields():
    """Test prediction endpoint with missing required fields"""
    with TestClient(app) as lifespanned_client:
        incomplete_input = {
            "MedInc": 8.3252
            # Missing other required fields
        }
        
        response = lifespanned_client.post("/lab/predict", json=incomplete_input)
        assert response.status_code == 422

def test_predict_endpoint_wrong_data_types():
    """Test prediction endpoint with wrong data types"""
    with TestClient(app) as lifespanned_client:
        invalid_input = {
            "MedInc": "string_value",  # Should be float
            "HouseAge": 41.0,
            "AveRooms": 6.984,
            "AveBedrms": 1.024,
            "Population": 322.0,
            "AveOccup": 2.556,
            "Latitude": 37.88,
            "Longitude": -122.23
        }
        
        response = lifespanned_client.post("/lab/predict", json=invalid_input)
        assert response.status_code == 422

def test_predict_endpoint_extra_fields():
    """Test prediction endpoint with extra fields (should be ignored by Pydantic)"""
    with TestClient(app) as lifespanned_client:
        input_with_extra = {
            "MedInc": 8.3252,
            "HouseAge": 41.0,
            "AveRooms": 6.984,
            "AveBedrms": 1.024,
            "Population": 322.0,
            "AveOccup": 2.556,
            "Latitude": 37.88,
            "Longitude": -122.23,
            "ExtraField": "should_be_forbid"  # Extra field
        }
        
        response = lifespanned_client.post("/lab/predict", json=input_with_extra)
        assert response.status_code == 422


#Tests for Health endpoint
def test_health_endpoint_returns_healthy_status():
    """Test that the health endpoint returns the correct response"""
    with TestClient(app) as client:
        response = client.get("/lab/health")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        assert "time" in response.json()


#Tests for Hello endpoint
def test_hello_endpoint_with_name_parameter():
    """Test the hello endpoint with a valid name parameter."""
    with TestClient(app) as client:
        response = client.get("/lab/hello?name=Sarah")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello Sarah"}

def test_hello_endpoint_with_different_parameter_values():
        """Test hello endpoint with different parameter inputs such as numeric inputs, special characters,
        and case sensitive name inputs"""
        with TestClient(app) as client:
            example_test_cases = [
                ("firstName lastName", "Hello firstName lastName"),
                ("Bob Clark", "Hello Bob Clark"),
                ("alice DePont", "Hello alice DePont"),
                ("123", "Hello 123"),
                ("user@example.com", "Hello user@example.com"),
                ("multi word name", "Hello multi word name"),
            ]
            
            for name_input, expected_message in example_test_cases:
                response = client.get(f"/lab/hello?name={name_input}")
                assert response.status_code == 200
                assert response.json() == {"message": expected_message}

def test_hello_endpoint_without_name_parameter():
    """Test that the hello endpoint without a name parameter returns an error"""
    with TestClient(app) as client:
        response = client.get("/lab/hello")
        assert response.status_code == 422
        assert "detail" in response.json()

def test_hello_endpoint_with_empty_name_parameter():
    """Test that the hello endpoint without a name parameter returns an error"""
    with TestClient(app) as client:
        response = client.get("/lab/hello?name=")
        assert response.status_code == 200

def test_hello_with_name_parameter_case():
    """Test that the parameter name is case sensitive"""
    with TestClient(app) as client:
        response = client.get("/lab/hello?Name=test")
        assert response.status_code == 422

def test_hello_with_multiple_name_parameters():
    """Test hello endpoint with multiple name parameters (FastAPI takes the last one)."""
    with TestClient(app) as client:
        response = client.get("/lab/hello?name=first&name=second")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello second"}


# #Test Root endpoint
def test_root_endpoint_returns_404():
    """Test that root endpoint returns 404 Not Found status error."""
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 404
        assert response.json() == {"detail": "Not Found"}


#Test docs endpoint
def test_docs_endpoint():
    """Test that /docs endpoint is accessible."""
    with TestClient(app) as client:
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

#Test OpenAPI endpoint
def test_docs_endpoint():
    """Test that /openapi.json endpoint is accessible."""
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200