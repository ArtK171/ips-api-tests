from pydantic import BaseModel, RootModel

class Alert(BaseModel):
    level: str
    level_str: str
    message: str
    action_message: str
    timestamp: str

class GetDeleteAlertResponce(RootModel[list[Alert]]):
    pass
