from datetime import datetime, timezone

import allure
import requests

from src.constants import API_TIMEOUT, BASE_URL, GLUCOSE_UNIT


class PumpsClient:
    timeout = API_TIMEOUT

    def __init__(self, base_url: str = BASE_URL) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = requests.Session()

    def close(self) -> None:
        self._session.close()

    @allure.step("GET /status для помпы {pump_id}")
    def get_status(self, pump_id: str) -> dict:
        response = self._session.get(
            f"{self._base_url}/api/v1/pumps/{pump_id}/status",
            timeout=self.timeout,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось получить статус помпы {pump_id}: "
                f"получен HTTP {response.status_code} {response.text}"
            )

        return response.json()

    @allure.step("Отправить глюкозу {value} через API для помпы {pump_id}")
    def send_glucose(self, pump_id: str, value: float) -> None:
        response = self._session.post(
            f"{self._base_url}/api/v1/pumps/{pump_id}/telemetry",
            json={
                "glucose_value": value,
                "glucose_unit": GLUCOSE_UNIT,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            timeout=self.timeout,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось отправить глюкозу {value} для помпы {pump_id}: "
                f"получен HTTP {response.status_code} {response.text}"
            )
