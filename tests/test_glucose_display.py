import allure
import pytest

from src.constants import (
    COMMA_DECIMAL_GLUCOSE_INPUT,
    DEVPANEL_INVALID_NUMBER_MESSAGE,
    DEVPANEL_SUCCESS_MESSAGE,
    EMPTY_GLUCOSE_INPUT,
    GLUCOSE_ABOVE_HIGH_BOUNDARY,
    GLUCOSE_ABOVE_LOW_BOUNDARY,
    GLUCOSE_BELOW_HIGH_BOUNDARY,
    GLUCOSE_BELOW_LOW_BOUNDARY,
    GLUCOSE_DEEP_HIGH,
    GLUCOSE_DEEP_LOW,
    GLUCOSE_EXTREMELY_HIGH,
    GLUCOSE_ON_HIGH_BOUNDARY,
    GLUCOSE_ON_LOW_BOUNDARY,
    GLUCOSE_TYPICAL_NORMAL,
    GLUCOSE_UINT64_MAX,
    GLUCOSE_UINT64_MAX_PLUS_ONE,
    GLUCOSE_ZERO,
    LABEL_HIGH,
    LABEL_LOW,
    LABEL_NORMAL,
    NEGATIVE_GLUCOSE_INPUT,
    NO_GLUCOSE_DISPLAY,
    NON_NUMERIC_GLUCOSE_INPUT,
)
from src.helpers import format_glucose_for_display
from src.pages.dashboard import DashboardPage


@allure.epic("UI-тесты инфузионной помпы")
@allure.feature("Отображение текущей глюкозы на панели управления")
class TestGlucoseDisplay:
    @pytest.mark.parametrize(
        ("glucose_value", "expected_label"),
        [
            pytest.param(
                GLUCOSE_DEEP_LOW,
                LABEL_LOW,
                id="deep-low-glucose-shows-low-label",
            ),
            pytest.param(
                GLUCOSE_BELOW_LOW_BOUNDARY,
                LABEL_LOW,
                id="below-low-boundary-by-0_1-shows-low-label",
            ),
            pytest.param(
                GLUCOSE_ON_LOW_BOUNDARY,
                LABEL_LOW,
                id="on-low-boundary-4_5-shows-low-label",
            ),
            pytest.param(
                GLUCOSE_ABOVE_LOW_BOUNDARY,
                LABEL_NORMAL,
                id="above-low-boundary-by-0_1-shows-normal-label",
            ),
            pytest.param(
                GLUCOSE_TYPICAL_NORMAL,
                LABEL_NORMAL,
                id="typical-normal-glucose-shows-normal-label",
            ),
            pytest.param(
                GLUCOSE_BELOW_HIGH_BOUNDARY,
                LABEL_NORMAL,
                id="below-high-boundary-by-0_1-shows-normal-label",
            ),
            pytest.param(
                GLUCOSE_ON_HIGH_BOUNDARY,
                LABEL_HIGH,
                id="on-high-boundary-10_0-shows-high-label",
            ),
            pytest.param(
                GLUCOSE_ABOVE_HIGH_BOUNDARY,
                LABEL_HIGH,
                id="above-high-boundary-by-0_1-shows-high-label",
            ),
            pytest.param(
                GLUCOSE_DEEP_HIGH,
                LABEL_HIGH,
                id="deep-high-glucose-shows-high-label",
            ),
            pytest.param(
                GLUCOSE_EXTREMELY_HIGH,
                LABEL_HIGH,
                id="extremely-high-glucose-shows-high-label",
            ),
            pytest.param(
                GLUCOSE_ZERO,
                LABEL_LOW,
                id="zero-glucose-shows-low-label",
            ),
            pytest.param(
                GLUCOSE_UINT64_MAX,
                LABEL_HIGH,
                id="uint64-max-glucose-shows-high-label",
            ),
        ],
    )
    @allure.story("Позитивные сценарии: значение и подпись с учётом границ уровней")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Дашборд показывает глюкозу {glucose_value} и подпись {expected_label}")
    def test_glucose_value_and_label_match_sent_value(
        self,
        dashboard: DashboardPage,
        glucose_value: float,
        expected_label: str,
    ):
        with allure.step(f"Отправляем глюкозу {glucose_value} через Devpanel"):
            dashboard.send_glucose(glucose_value)

        expected_value = format_glucose_for_display(glucose_value)

        with allure.step(f"Проверяем отображаемое значение {expected_value}"):
            dashboard.expect_glucose_value(expected_value)
            actual_value = dashboard.glucose_value_text()

        assert actual_value == expected_value, (
            f"На дашборде должно отображаться значение глюкозы {expected_value}, "
            f"получено {actual_value}"
        )

        with allure.step(f"Проверяем подпись уровня {expected_label}"):
            dashboard.expect_glucose_level_label(expected_label)
            actual_label = dashboard.glucose_level_label_text()

        assert actual_label == expected_label, (
            f"Под значением глюкозы {glucose_value} должна быть подпись {expected_label!r}, "
            f"получена {actual_label!r}"
        )

    @allure.story("Граничные значения: переполнение 64-битного числа")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Значение 2^64 + 1 округляется до 2^64 на дашборде")
    def test_uint64_plus_one_is_rounded_to_uint64_max(
        self,
        dashboard: DashboardPage,
    ):
        with allure.step(f"Отправляем глюкозу {GLUCOSE_UINT64_MAX_PLUS_ONE} через Devpanel"):
            dashboard.send_glucose(GLUCOSE_UINT64_MAX_PLUS_ONE)

        expected_value = format_glucose_for_display(GLUCOSE_UINT64_MAX)

        with allure.step(f"Проверяем, что отображается округлённое значение {expected_value}"):
            dashboard.expect_glucose_value(expected_value)
            actual_value = dashboard.glucose_value_text()

        assert actual_value == expected_value, (
            f"Значение {GLUCOSE_UINT64_MAX_PLUS_ONE} должно округлиться до "
            f"{expected_value} (двойная точность не различает 2^64 и 2^64 + 1), "
            f"получено {actual_value!r}"
        )

        with allure.step(f"Проверяем подпись уровня {LABEL_HIGH}"):
            dashboard.expect_glucose_level_label(LABEL_HIGH)
            actual_label = dashboard.glucose_level_label_text()

        assert actual_label == LABEL_HIGH, (
            f"Под значением {GLUCOSE_UINT64_MAX_PLUS_ONE} должна быть подпись "
            f"{LABEL_HIGH!r}, получена {actual_label!r}"
        )

    @allure.story("Начальное состояние: телеметрия ещё не поступала")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Новая помпа отображается без данных о глюкозе")
    def test_new_pump_shows_no_glucose_data(self, dashboard: DashboardPage):
        actual_value = dashboard.glucose_value_text()

        assert actual_value == NO_GLUCOSE_DISPLAY, (
            f"Для помпы без телеметрии должно отображаться {NO_GLUCOSE_DISPLAY!r}, "
            f"получено {actual_value!r}"
        )

    @pytest.mark.parametrize(
        "invalid_input",
        [
            pytest.param(NON_NUMERIC_GLUCOSE_INPUT, id="non-numeric-string"),
            pytest.param(NEGATIVE_GLUCOSE_INPUT, id="negative-value"),
            pytest.param(EMPTY_GLUCOSE_INPUT, id="empty-value"),
        ],
    )
    @allure.story("Негативный сценарий: некорректный ввод в поле Devpanel")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Devpanel отклоняет некорректное значение глюкозы {invalid_input!r}")
    def test_devpanel_rejects_invalid_input(
        self,
        dashboard: DashboardPage,
        invalid_input: str,
    ):
        with allure.step(f"Вводим некорректное значение {invalid_input!r}"):
            dashboard.enter_devpanel_value(invalid_input)
            dashboard.submit_devpanel()

        with allure.step("Проверяем сообщение об ошибке в Devpanel"):
            dashboard.expect_devpanel_result(DEVPANEL_INVALID_NUMBER_MESSAGE)
            actual_result = dashboard.devpanel_result_text()

        assert actual_result == DEVPANEL_INVALID_NUMBER_MESSAGE, (
            f"Devpanel должен отклонить значение {invalid_input!r} и показать "
            f"{DEVPANEL_INVALID_NUMBER_MESSAGE!r}, показан {actual_result!r}"
        )

        with allure.step("Проверяем, что значение глюкозы не изменилось"):
            dashboard.expect_glucose_value(NO_GLUCOSE_DISPLAY)
            actual_value = dashboard.glucose_value_text()

        assert actual_value == NO_GLUCOSE_DISPLAY, (
            f"Некорректный ввод {invalid_input!r} не должен менять значение глюкозы, "
            f"должно остаться {NO_GLUCOSE_DISPLAY!r}, получено {actual_value!r}"
        )

    @allure.story("Позитивный сценарий: десятичная запятая в поле Devpanel")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("Devpanel принимает значение с десятичной запятой")
    def test_devpanel_accepts_comma_as_decimal_separator(
        self,
        dashboard: DashboardPage,
    ):
        with allure.step(f"Вводим значение {COMMA_DECIMAL_GLUCOSE_INPUT!r} с запятой"):
            dashboard.enter_devpanel_value(COMMA_DECIMAL_GLUCOSE_INPUT)
            dashboard.submit_devpanel()

        with allure.step("Проверяем, что Devpanel принял значение"):
            dashboard.expect_devpanel_result(DEVPANEL_SUCCESS_MESSAGE)
            actual_result = dashboard.devpanel_result_text()

        assert actual_result == DEVPANEL_SUCCESS_MESSAGE, (
            f"Devpanel должен принять значение {COMMA_DECIMAL_GLUCOSE_INPUT!r} и показать "
            f"{DEVPANEL_SUCCESS_MESSAGE!r}, показан {actual_result!r}"
        )

        expected_value = format_glucose_for_display(
            float(COMMA_DECIMAL_GLUCOSE_INPUT.replace(",", "."))
        )

        with allure.step(f"Проверяем отображаемое значение {expected_value}"):
            dashboard.expect_glucose_value(expected_value)
            actual_value = dashboard.glucose_value_text()

        assert actual_value == expected_value, (
            f"Значение {COMMA_DECIMAL_GLUCOSE_INPUT!r} должно отобразиться как "
            f"{expected_value}, получено {actual_value!r}"
        )
