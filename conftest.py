"""Shared setup for the TaskBoard Selenium tests.

Every test gets a fresh headless Chrome. The address of the app comes from BASE_URL:
    in the Jenkins pipeline   http://web:5000  (the app's container, on the same Docker network)
    on your own machine       http://localhost:8090  (the default)
"""

from __future__ import annotations

import os
import time
import urllib.request
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8090").rstrip("/")


@pytest.fixture(scope="session", autouse=True)
def app_is_up():
    """Wait (up to 90 s) until the app answers /health, so a slow start is not a test failure."""
    deadline = time.time() + 90
    last_error = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{BASE_URL}/health", timeout=5) as response:
                if response.status == 200:
                    return
        except Exception as exc:  # not up yet
            last_error = exc
        time.sleep(2)
    pytest.exit(f"The app at {BASE_URL} did not become healthy: {last_error}", returncode=3)


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")           # no screen on the EC2: run Chrome headless
    options.add_argument("--no-sandbox")              # needed inside a Docker container
    options.add_argument("--disable-dev-shm-usage")   # Docker's /dev/shm is small
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,900")
    if os.environ.get("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]
    service = Service(os.environ["CHROMEDRIVER"]) if os.environ.get("CHROMEDRIVER") else Service()

    browser = webdriver.Chrome(service=service, options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def unique_title() -> str:
    """A task title no other test (or earlier run) uses, so tests never see each other's data."""
    return f"Selenium task {uuid.uuid4().hex[:8]}"
