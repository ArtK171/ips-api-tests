from pydantic import BaseModel


class GetStatusResponse(BaseModel):
    is_on: bool | None
    current_glucose_value: float | None
    glucose_level: str | None
    alert_level: str | None
    bolus_status: str | None
    basal_speed_pc: int | None
    manual_action_required: bool | None
    message: str | None
    action_message: str | None
    alerts_count: int
