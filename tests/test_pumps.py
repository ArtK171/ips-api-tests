from ast import mod
import stat
from turtle import pu
from urllib import response

import allure
from attr import validate
from pydantic import TypeAdapter
import pytest
from datetime import datetime, timezone
from random import randint, choices
from requests import Response


from src.api_client.models.send_telemetry_request import SendTelemetryRequest
from src.api_client.api_client import ApiClient

from src.api_client.models.get_status_response import GetStatusResponse
from src.data.expected import off_pump_status_response
from src.api_client.models.get_alerts_responce import Alert, GetAlertsResponce
from src.api_client.models.get_deliver_bolus_responce import GetDeliverBolusResponce
from src.api_client.models.get_pump_reset_responce import GetPumpResetResponce


def status_code_check(response: Response, code: int):
    assert response.status_code == code, f"Получен статус-код {response.status_code}, вместо ожидаемого {code}"

def unusual_pump_id(seed: int) -> str:
    symbols = "abcdefg!@#$%^&*()+-_=абвгдеё012345"
    if seed == 0:
          return "".join([symbols[randint(0,6)] for _ in range(5)])
    elif seed <= 2:
        return "".join([symbols[randint(7,20)] for _ in range(5)])
    elif seed <= 4:
        return "".join([symbols[randint(21,27)] for _ in range(5)])
    else:
        return "".join([symbols[randint(28,33)] for _ in range(5)])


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


@allure.feature("Тестирование оповещений")
@allure.title("Проверка запроса списка оповещений")
def test_get_alerts(api_client, pump_id: str):
    response = api_client.get_alerts(pump_id)
    data = GetAlertsResponce.model_validate(response.json())

    with allure.step("Проверка статус-кода"):
        status_code_check(response, 200)


@allure.title("Проверка удаления существующего оповещения")
def test_delete_existing_alert(api_client, pump_id: str):
    time = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    api_client.send_telemetry(pump_id, SendTelemetryRequest(
        glucose_value=randint(0,44)/10,
        glucose_unit="mmol/L",
        timestamp=time
    ))
    response = api_client.get_alerts(pump_id)
    data = GetAlertsResponce.model_validate(response.json())
    alert = data.root[randint(0, len(data.root) - 1)]
    response = api_client.delete_alert(pump_id, alert)
    data = GetAlertsResponce.model_validate(response.json())

    with allure.step("Проверка статус-кода и удаления оповещения"):
        status_code_check(response, 200)
        assert alert not in data.root, f"Удалённое оповещение осталось в списке"


@allure.title("Проверка удаления несуществующего оповещения")
def test_delete_not_existing_alert(api_client, pump_id: str):
    time = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    api_client.send_telemetry(pump_id, SendTelemetryRequest(
        glucose_value=randint(0,44)/10,
        glucose_unit="mmol/L",
        timestamp=time
    ))
    response = api_client.get_alerts(pump_id)
    old_data = GetAlertsResponce.model_validate(response.json())
    alert = old_data.root[0]
    alert.timestamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    
    with allure.step("Проверка статус-кода ответа при удалении и совпадения списка оповещений после удаления"):
        status_code_check(api_client.delete_alert(pump_id, alert), 422)
        new_data = GetAlertsResponce.model_validate(api_client.get_alerts(pump_id).json())
        assert new_data == old_data, f"Списки оповещений не совпадают"


@allure.title("Проверка удаления оповещения с некорректными данными")
def test_delete_wrong_alert(api_client, pump_id: str):
    symbols = "abcdefg!@#$%^&*()+-_=абвгдеё012345"
    alert = Alert(
        level="".join(choices(symbols, k=6)),
        level_str="".join(choices(symbols, k=6)),
        message="".join(choices(symbols, k=6)),
        action_message="".join(choices(symbols, k=6)),
        timestamp="".join(choices(symbols, k=6))
    )
    old_data = GetAlertsResponce.model_validate(api_client.get_alerts(pump_id).json())
    
    with allure.step("Проверка статус-кода ответа при удалении и совпадения списка оповещений после удаления"):
        status_code_check(api_client.delete_alert(pump_id, alert), 422)
        new_data = GetAlertsResponce.model_validate(api_client.get_alerts(pump_id).json())
        assert new_data == old_data, f"Списки оповещений не совпадают"


@allure.title("Проверка удаления всех оповещений помпы")
def test_delete_all_alerts(api_client, pump_id: str):
    response = api_client.delete_all_alerts(pump_id)
    print(response.text[:200])

    with allure.step("Проверка статус-кода ответа при удалении и совпадения списка оповещений после удаления"):
        status_code_check(response, 200)
        data = GetAlertsResponce.model_validate(response.json())
        assert data.root == [], f"Не все оповещения удалены"


@allure.feature("Тестирование управления введением болюса")
@allure.title("Введение при различном уровне глюкозы")
@pytest.mark.parametrize("val", [randint(0,44)/10, 4.5, randint(46,99)/10, 10, randint(101,200)/10])
def test_deliver_bolus(api_client, pump_id: str, val):
    time = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    api_client.send_telemetry(pump_id, SendTelemetryRequest(
        glucose_value=val,
        glucose_unit="mmol/L",
        timestamp=time
    ))
    response = api_client.deliver_bolus(pump_id)
    data = GetDeliverBolusResponce.model_validate(response.json())

    with allure.step("Проверка статус-кода и текста сообщения"):
        status_code_check(response, 200)
        assert data.message == "Болюс введен", f"Болюс не введён; message={data.message}"


@allure.title("Разблокировка помпы при различном уровне глюкозы")
@pytest.mark.parametrize("val", [randint(0,44)/10, 4.5, randint(46,99)/10, 10, randint(101,200)/10])
def test_deliver_bolus(api_client, pump_id: str, val):
    time = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    api_client.send_telemetry(pump_id, SendTelemetryRequest(
        glucose_value=val,
        glucose_unit="mmol/L",
        timestamp=time
    ))
    response = api_client.pump_reset_block(pump_id)
    data = GetPumpResetResponce.model_validate(response.json())

    with allure.step("Проверка статус-кода и текста сообщения"):
        if val <= 4.5:
            status_code_check(response, 403)
            assert data.message == "Блокировка помпы не может быть снята при текущем уровне глюкозы", f"message={data.message}"
        else:
            status_code_check(response, 200)
            assert data.message == "Блокировка помпы снята", f"message={data.message}"
        
