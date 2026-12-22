from pydantic import BaseModel


class SendPumpDeleteAlertRequest(BaseModel):
    level: str
    level_str: str
    message: str
    action_message: str
    timestamp: str
