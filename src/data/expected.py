from src.api_client.models.get_status_responce import GetStatusResponce


def off_pump_status_response() -> GetStatusResponce:
    return GetStatusResponce(
        is_on=True,
        current_glucose_value=None,
        glucose_level="normal",
        alert_level="off",
        bolus_status="allowed",
        basal_speed_pc=100,
        manual_action_required=False,
        message="",
        action_message="",
        alerts_count=0
    )
