import allure
from playwright.sync_api import Page, expect

from src.constants import (
    DEVPANEL_SUCCESS_MESSAGE,
    DASHBOARD_URL,
    NO_GLUCOSE_DISPLAY,
    UI_UPDATE_TIMEOUT_MS,
)


class DashboardPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._pump_id_input = page.locator(
            'header input[placeholder="например, student_ivanov"]'
        )
        self._apply_button = page.locator('header button:has-text("Применить")')
        self._devpanel_input = page.locator(".dev-panel-input")
        self._devpanel_send_button = page.locator(".dev-panel-btn")
        self._devpanel_result = page.locator(".dev-panel-result")
        self._glucose_display = page.locator(".glucose-display")
        self._glucose_value = page.locator(".glucose-value")
        self._glucose_level_label = page.locator(".glucose-level-label")
        self._alerts_badge = page.locator("#alarms")

    @allure.step("Открыть страницу Панель управления")
    def open(self) -> None:
        self._page.goto(DASHBOARD_URL)
        expect(self._pump_id_input).to_be_visible(timeout=UI_UPDATE_TIMEOUT_MS)

    @allure.step("Выбрать помпу {pump_id} в поле Название помпы")
    def set_pump_id(self, pump_id: str) -> None:
        self._pump_id_input.fill(pump_id)
        self._apply_button.click()
        expect(self._glucose_display).to_be_visible(timeout=UI_UPDATE_TIMEOUT_MS)

    @allure.step("Дождаться, что данные глюкозы ещё не поступали")
    def expect_no_glucose_data(self) -> None:
        expect(self._glucose_value).to_have_text(
            NO_GLUCOSE_DISPLAY,
            timeout=UI_UPDATE_TIMEOUT_MS,
        )

    @allure.step("Ввести {value} в поле Devpanel")
    def enter_devpanel_value(self, value: str) -> None:
        self._devpanel_input.fill(value)

    @allure.step("Нажать Отправить в Devpanel")
    def submit_devpanel(self) -> None:
        self._devpanel_send_button.click()

    @allure.step("Дождаться ответа Devpanel: {expected}")
    def expect_devpanel_result(self, expected: str) -> None:
        expect(self._devpanel_result).to_have_text(
            expected,
            timeout=UI_UPDATE_TIMEOUT_MS,
        )

    @allure.step("Отправить глюкозу {value} через Devpanel")
    def send_glucose(self, value: float | int) -> None:
        self.enter_devpanel_value(str(value))
        self.submit_devpanel()
        self.expect_devpanel_result(DEVPANEL_SUCCESS_MESSAGE)

    @allure.step("Дождаться отображаемого значения глюкозы {expected}")
    def expect_glucose_value(self, expected: str) -> None:
        expect(self._glucose_value).to_have_text(
            expected,
            timeout=UI_UPDATE_TIMEOUT_MS,
        )

    @allure.step("Дождаться подписи уровня глюкозы {expected}")
    def expect_glucose_level_label(self, expected: str) -> None:
        expect(self._glucose_level_label).to_have_text(
            expected,
            timeout=UI_UPDATE_TIMEOUT_MS,
        )

    @allure.step("Дождаться счетчика тревог {expected} в левом меню")
    def expect_alerts_counter(self, expected: int) -> None:
        expect(self._alerts_badge).to_have_text(
            str(expected),
            timeout=UI_UPDATE_TIMEOUT_MS,
        )

    @allure.step("Проверить, что счетчик тревог в левом меню не отображается")
    def expect_no_alerts_counter(self) -> None:
        expect(self._alerts_badge).not_to_be_visible(timeout=UI_UPDATE_TIMEOUT_MS)

    @allure.step("Получить отображаемое значение глюкозы")
    def glucose_value_text(self) -> str:
        return self._glucose_value.inner_text()

    @allure.step("Получить подпись уровня глюкозы")
    def glucose_level_label_text(self) -> str:
        return self._glucose_level_label.inner_text()

    @allure.step("Получить ответ последней отправки в Devpanel")
    def devpanel_result_text(self) -> str:
        return self._devpanel_result.inner_text()

    @allure.step("Получить счетчик тревог из левого меню")
    def alerts_counter_text(self) -> str:
        return self._alerts_badge.inner_text()

    @allure.step("Получить количество элементов счетчика тревог")
    def alerts_badge_count(self) -> int:
        return self._alerts_badge.count()
