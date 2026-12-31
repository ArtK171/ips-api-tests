from pydantic import BaseModel


class GetPumpResetResponce(BaseModel):
    status: str
    message: str
