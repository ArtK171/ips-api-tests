from pydantic import BaseModel


class SendTelemetryRequest(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: str
