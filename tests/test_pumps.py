import allure
from attr import validate
import pytest
from datetime import datetime, timezone
from random import randint
from requests import Response


from src.api_client.models.send_telemetry_request import SendTelemetryRequest
from src.api_client.api_client import ApiClient
from src.data import expected
from src.api_client.models.get_status_response import GetStatusResponse
from src.data.expected import off_pump_status_response


def status_code_check(response: Response, code: int):
    assert response.status_code == code, f"Получен статус-код {response.status_code}, вместо ожидаемого {code}"

def unusual_pump_id(seed: int) -> str:
    symbols = "abcdefg!@#$%^&*()абвгдеё012345"
    if seed == 0:
          return "".join([symbols[randint(0,6)] for _ in range(5)])
    elif seed <= 2:
        return "".join([symbols[randint(7,16)] for _ in range(5)])
    elif seed <= 4:
        return "".join([symbols[randint(17,23)] for _ in range(5)])
    else:
        return "".join([symbols[randint(24,29)] for _ in range(5)])


@allure.feature("Тестирование запроса статуса помпы")
@allure.title("Проверка статус-кода и ответа на запрос")
def test_get_status(api_client, pump_id: str):
    response = api_client.get_status(pump_id)
    data = GetStatusResponse.model_validate(response.json())

    with allure.step("Проверка статус-кода и содержания ответа"):
        status_code_check(response, 200)
        assert data == off_pump_status_response(), f"Содержание ответа не соответствует ожидаемому"


@allure.title("Изменение статуса после отправки телеметрии")
@pytest.mark.parametrize("valx10", [*range(0, 45, 15), *range(45, 100, 25), 100, 120])
def test_after_telemetry(api_client, pump_id: str, valx10: int):
    val = float(valx10)/10
    time = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    api_client.send_telemetry(pump_id, SendTelemetryRequest(
        glucose_value=val,
        glucose_unit="mmol/L",
        timestamp=time
    ))
    if val <= 4.5:
            level = "low"
    elif val < 10:
        level = "normal"
    else:
        level = "high"
    response = api_client.get_status(pump_id)
    print(response)
    data = GetStatusResponse.model_validate(response.json())
    
    with allure.step("Проверка статус-кода и изменения данных"):
        status_code_check(response, 200)
        assert data.current_glucose_value == val, f"Значение глюкозы {data.current_glucose_value}, вместо ожидаемого {val}"
        assert data.glucose_level == level, f"Уровень глюкозы {data.glucose_level}, вместо ожидаемого {level}"


@allure.title("Реакция на нетипичные id помпы")
@pytest.mark.parametrize("seed", [0,1,2,3,4,5])
def test_unusual_pump_id(api_client, seed):
    response = api_client.get_status(unusual_pump_id(seed))
    data = GetStatusResponse.model_validate(response.json())

    with allure.step("Проверка статус-кода и содержания ответа"):
        status_code_check(response, 200)
        assert data == off_pump_status_response(), f"Содержание ответа не соответствует ожидаемому"
