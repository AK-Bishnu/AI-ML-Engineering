from pydantic import BaseModel, Field


class URLRequest(BaseModel):
    url: str = Field(..., min_length=1)


class PredictionResponse(BaseModel):
    url: str
    prediction: str
    phishing_probability: float
    legitimate_probability: float