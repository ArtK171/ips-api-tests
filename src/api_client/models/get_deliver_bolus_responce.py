from pydantic import BaseModel


class GetDeliverBolusResponce(BaseModel):
    status: str
    message: str
