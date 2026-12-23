import allure
import pytest

from src.client import PumpsClient
from src.constants import (
    GLUCOSE_DEEP_HIGH,
    GLUCOSE_DEEP_LOW,
    GLUCOSE_EXTREMELY_HIGH,
    GLUCOSE_ON_HIGH_BOUNDARY,
    GLUCOSE_ON_LOW_BOUNDARY,
    GLUCOSE_TYPICAL_NORMAL,
    GLUCOSE_UINT64_MAX_PLUS_ONE,
    GLUCOSE_ZERO,
)
from src.helpers import format_glucose_for_display
from src.pages.dashboard import DashboardPage


@allure.epic("UI-тесты инфузионной помпы")
@allure.feature("Счетчик тревог в левом меню")
class TestAlertsCounter:
    @pytest.mark.parametrize(
        "glucose_value",
        [
            pytest.param(GLUCOSE_DEEP_LOW, id="deep-low-glucose"),
            pytest.param(GLUCOSE_ON_LOW_BOUNDARY, id="low-glucose-on-boundary-4_5"),
            pytest.param(GLUCOSE_ON_HIGH_BOUNDARY, id="high-glucose-on-boundary-10_0"),
            pytest.param(GLUCOSE_DEEP_HIGH, id="deep-high-glucose"),
            pytest.param(GLUCOSE_EXTREMELY_HIGH, id="extremely-high-glucose"),
            pytest.param(GLUCOSE_ZERO, id="zero-glucose"),
            pytest.param(GLUCOSE_UINT64_MAX_PLUS_ONE, id="uint64-max-plus-one-glucose"),
        ],
    )
    @allure.story("Позитивные сценарии: отклонение глюкозы добавляет тревогу")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Счетчик тревог увеличивается на 1 при глюкозе {glucose_value}")
    def test_alerts_counter_increases_by_one(
        self,
        dashboard: DashboardPage,
        api_client: PumpsClient,
        pump_id: str,
        glucose_value: float,
    ):
        with allure.step("Читаем исходное значение счетчика тревог"):
            initial_count = api_client.get_status(pump_id)["alerts_count"]

        with allure.step(f"Отправляем глюкозу {glucose_value} через Devpanel"):
            dashboard.send_glucose(glucose_value)

        expected_count = initial_count + 1

        with allure.step(f"Проверяем, что счетчик стал равен {expected_count}"):
            dashboard.expect_alerts_counter(expected_count)
            actual_counter = dashboard.alerts_counter_text()

        assert actual_counter == str(expected_count), (
            f"Счетчик тревог в левом меню должен увеличиться на 1 и стать равен "
            f"{expected_count}, получен {actual_counter}"
        )

    @allure.story("Негативный сценарий: нормальная глюкоза не создаёт тревог")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Счетчик тревог не меняется при нормальной глюкозе")
    def test_normal_glucose_does_not_change_alerts_counter(
        self,
        dashboard: DashboardPage,
        api_client: PumpsClient,
        pump_id: str,
    ):
        with allure.step("Читаем исходное значение счетчика тревог"):
            initial_count = api_client.get_status(pump_id)["alerts_count"]

        with allure.step(f"Отправляем нормальную глюкозу {GLUCOSE_TYPICAL_NORMAL} через Devpanel"):
            dashboard.send_glucose(GLUCOSE_TYPICAL_NORMAL)

        with allure.step("Проверяем, что дашборд обновил значение глюкозы"):
            dashboard.expect_glucose_value(
                format_glucose_for_display(GLUCOSE_TYPICAL_NORMAL)
            )

        with allure.step("Проверяем, что тревоги не были созданы"):
            count_after = api_client.get_status(pump_id)["alerts_count"]

        assert count_after == initial_count, (
            f"При нормальной глюкозе количество тревог не должно измениться: "
            f"было {initial_count}, стало {count_after}"
        )

        dashboard.expect_no_alerts_counter()
        badge_elements = dashboard.alerts_badge_count()

        assert badge_elements == 0, (
            f"Счетчик тревог в левом меню не должен отображаться при нормальной "
            f"глюкозе, найдено элементов счетчика: {badge_elements}"
        )
