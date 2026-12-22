import allure
import requests
from requests import Response

from src.api_client.models.send_telemetry_request import SendTelemetryRequest
from src.api_client.models.send_pump_delete_alert_request import SendPumpDeleteAlertRequest


class ApiClient:
    def __init__(self):
        self._BASE_URL = "https://ips.alexgallax-edu.ru"

    def close(self):
        self.session.close()

    @allure.step("Получение статуса помпы {pump_id}")
    def get_status(self, pump_id: str) -> Response:
        path = f"api/v1/pumps/{pump_id}/status"
        return requests.get(url = f"{self._BASE_URL}/{path}")

    @allure.step("Получение оповещений помпы {pump_id}")
    def get_alert(self, pump_id: str) -> Response:
        path = f"api/v1/pumps/{pump_id}/alerts"
        return requests.get(url = f"{self._BASE_URL}/{path}")

    @allure.step("Отправка телеметрии помпы {pump_id}")
    def send_telemetry(self, pump_id: str, payload: SendTelemetryRequest) -> Response:
        path = f"api/v1/pumps/{pump_id}/telemetry"
        return requests.post(
            url = f"{self._BASE_URL}/{path}",
            json = payload.model_dump()
        )

    @allure.step("Введение болюса у помпы {pump_id}")
    def deliver_bolus(self, pump_id: str) -> Response:
        path = f"api/v1/pumps/{pump_id}/bolus/deliver"
        return requests.post(url = f"{self._BASE_URL}/{path}")

    @allure.step("Сброс блокировки помпы {pump_id}")
    def pump_reset_block(self, pump_id: str) -> Response:
        path = f"api/v1/pumps/{pump_id}/block/reset"
        return requests.post(url = f"{self._BASE_URL}/{path}")

    @allure.step("Удаление оповещения помпы {pump_id}")
    def delete_alert(self, pump_id: str, alert: SendPumpDeleteAlertRequest) -> Response:
        path = f"api/v1/pumps/{pump_id}/alerts"
        return requests.delete(
            url = f"{self._BASE_URL}/{path}",
            json = alert.model_dump()
        )

    @allure.step("Удаление всех оповещений помпы {pump_id}")
    def delete_all_alerts(self, pump_id: str) -> Response:
        path = f"api/v1/pumps/{pump_id}/alerts/all"
        return requests.delete(url = f"{self._BASE_URL}/{path}")

