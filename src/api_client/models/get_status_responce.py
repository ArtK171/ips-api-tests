from pydantic import BaseModel


class GetStatusResponce(BaseModel):
    is_on: bool
    current_glucose_value: float
    glucose_level: str
    alert_level: str
    bolus_status: str
    basal_speed_pc: int
    manual_action_required: bool
    message: str
    action_message: str
    alerts_count: int
