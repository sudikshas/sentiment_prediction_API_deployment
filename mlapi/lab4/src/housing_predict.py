import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from joblib import load
from pydantic import BaseModel

from pydantic import BaseModel,field_validator, Field
from fastapi_simple_redis_cache.NaiveCache import NaiveCache

from typing import List
from datetime import datetime
import numpy as np
import pickle
import os

logger = logging.getLogger(__name__)
model = None
# Load in the trained model
# current_dir = os.path.dirname(__file__)``
# model_path = os.path.join(current_dir, '..', 'model_pipeline.pkl')
# model = joblib.load(model_path)

LOCAL_REDIS_URL = "redis://localhost:6379/0"


@asynccontextmanager
async def lifespan_mechanism(app: FastAPI):
    logging.info("Starting up Lab3 API")

    # Load the Model on Startup
    global model
    model = load("model_pipeline.pkl")

    yield
    # We don't need a shutdown event for our system, but we could put something
    # here after the yield to deal with things during shutdown
    logging.info("Shutting down Lab3 API")


sub_application_housing_predict = FastAPI(lifespan=lifespan_mechanism)

REDIS_HOST_URL =  os.getenv("REDIS_URL", "localhost")  # TODO: replace this according to the Lab Requirements
REDIS_HOST_PORT = int(os.getenv("REDIS_PORT", "6379"))  # TODO: replace this according to the Lab Requirements

sub_application_housing_predict.add_middleware(
    NaiveCache,
    redis_host=REDIS_HOST_URL,
    redis_port=REDIS_HOST_PORT,
    redis_db=0,
    redis_prefix="w255-cache-prediction",
    excluded_paths=["/lab/health"]
)  # TODO: replace this according to Lab Requirements


class House(BaseModel):
    # TODO: Add things to this model, you must use this for your application
    """
    Pydantic model for input data (request) for housing prediction
    Based on the California Housing Dataset features
    """
    MedInc: float      # Median income in block group
    HouseAge: float    # Median house age in block group  
    AveRooms: float    # Average number of rooms per household
    AveBedrms: float   # Average number of bedrooms per household
    Population: float  # Block group population
    AveOccup: float    # Average number of household members
    Latitude: float #= Field(..., ge=-90, le=90, description="Value error, Invalid value for Latitude")   # latitude
    Longitude: float #= Field(..., ge=-180, le=180, description="Value error, Invalid value for Longitude")  # longitude
    model_config = {
        "extra": "forbid"
    }

    @field_validator('Latitude')
    @classmethod
    def validate_latitude(cls, v):
        """Check that latitude is within valid geographic limits"""
        if not -90 <= v <= 90:
            raise ValueError("Invalid value for Latitude")
        return v
    
    @field_validator('Longitude')
    @classmethod
    def validate_longitude(cls, v):
        """Check that longitude is within valid geographic limits"""
        if not -180 <= v <= 180:
            raise ValueError("Invalid value for Longitude")
        return v

    def to_array(self):
        """Convert single house to numpy array"""
        return np.array([[
            self.MedInc,
            self.HouseAge,
            self.AveRooms,
            self.AveBedrms,
            self.Population,
            self.AveOccup,
            self.Latitude,
            self.Longitude
        ]])
    


class ListHouses(BaseModel):
    # TODO: Add things to this model, you must use this for your application
    """Pydantic model for an input of a list of houses"""
    houses: List[House]

    def to_array(self):
        """Convert list of houses to vectorized numpy array"""
        return np.array([[
            house.MedInc,
            house.HouseAge,
            house.AveRooms,
            house.AveBedrms,
            house.Population,
            house.AveOccup,
            house.Latitude,
            house.Longitude
        ] for house in self.houses])
    


class SingleHousePrediction(BaseModel):
    # TODO: Add things to this model, you must use this for your application
    """
    Pydantic model for output data (response) for housing prediction
    Returns housing prediction value 
    """
    prediction: float


class MultiHousePrediction(BaseModel):
    # TODO: Add things to this model, you must use this for your application
    """
    Pydantic model for output data (response) for housing prediction
    Returns list of housing prediction values 
    """
    predictions:  List[float]





# Do not change this function name.
# See the Input Vectorization subsection in the readme for more instructions
@sub_application_housing_predict.post("/bulk-predict",response_model=MultiHousePrediction)
async def multi_predict(input_data: ListHouses):
    #pass
    # Args: houses: ListHouses object containing a list of House objects
    # Returns: MultiHousePrediction with a list of predicted house values

    features = input_data.to_array()
    predictions = model.predict(features) # Vectorized prediction - NO LOOPS!
    return {"predictions": predictions.tolist()}

    #return {"predictions": [float(p) for p in predictions]}

# Endpoints
@sub_application_housing_predict.get("/health")
async def health_check():
    """Health check endpoint that returns the current date/time"""
    return {"time": datetime.now().isoformat()}

@sub_application_housing_predict.get("/hello")
async def hello(name: str):
    """Endpoint that returns a hello greeting to the user with their name"""
    return {"message": f"Hello {name}"}


@sub_application_housing_predict.post("/predict", response_model=SingleHousePrediction)
async def predict_housing_median_price(input_data: House):
    # Args: houses: House object
    # Returns: SingleHousePrediction with a single predicted house value

    # Convert input to numpy array format expected by sklearn
    # feature_array = np.array([
    #     input_data.MedInc,
    #     input_data.HouseAge,
    #     input_data.AveRooms,
    #     input_data.AveBedrms,
    #     input_data.Population,
    #     input_data.AveOccup,
    #     input_data.Latitude,
    #     input_data.Longitude
    # ])

    # prediction = model.predict(feature_array.reshape(1, -1))[0]
    #global model
    features = input_data.to_array()
    prediction = model.predict(features)[0]
    return {"prediction": float(prediction)}

        