from uuid import uuid4

import pytest
from playwright.sync_api import sync_playwright

from src.client import PumpsClient
from src.constants import BROWSER_HEADLESS
from src.pages.dashboard import DashboardPage


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=BROWSER_HEADLESS)
        yield browser
        browser.close()


@pytest.fixture
def context(browser):
    context = browser.new_context()
    yield context
    context.close()


@pytest.fixture
def page(context):
    page = context.new_page()
    yield page
    page.close()


@pytest.fixture
def pump_id() -> str:
    return str(uuid4())


@pytest.fixture
def dashboard(page, pump_id) -> DashboardPage:
    dashboard = DashboardPage(page)
    dashboard.open()
    dashboard.set_pump_id(pump_id)
    dashboard.expect_no_glucose_data()

    return dashboard


@pytest.fixture
def api_client():
    client = PumpsClient()
    yield client
    client.close()
