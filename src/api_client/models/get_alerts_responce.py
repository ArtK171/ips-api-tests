from pydantic import BaseModel, RootModel

class Alert(BaseModel):
    level: str | None
    level_str: str | None
    message: str | None
    action_message: str | None
    timestamp: str | None

class GetAlertsResponce(RootModel[list[Alert]]):
    pass
