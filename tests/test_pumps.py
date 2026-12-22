import allure
import pytest


from src.api_client.api_client import ApiClient
from src.data import expected
from src.api_client.models.get_status_responce import GetStatusResponce
from src.data.expected import off_pump_status_response


@allure.feature("Тестирование запроса статуса помпы")
@allure.title("Проверка статус-кода и ответа на запрос")
def test_get_status(api_client, pump_id: str):
    response = api_client.get_status(pump_id)
    data = GetStatusResponce.model_validate(response.json())

    with allure.step("Проверка статус-кода и содержания ответа"):
        assert response.status_code == 200, f"Статус-код {response.status_code}, вместо ожидаемого 200"
        assert data == off_pump_status_response(), f"Содержание ответа не соответствует ожидаемому"
