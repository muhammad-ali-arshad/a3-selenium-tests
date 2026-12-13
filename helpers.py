"""Small helpers the tests share: add a task through the form, find a task's row in the list."""

from __future__ import annotations

from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import Select, WebDriverWait


def _page_replaced(old_page: WebElement):
    """True once the old page is gone. Chrome reports a removed page either as a stale element
    or, mid-navigation, as 'Node ... does not belong to the document'; both mean it changed."""
    def check(_driver) -> bool:
        try:
            old_page.is_enabled()
            return False
        except (StaleElementReferenceException, WebDriverException):
            return True
    return check


def click_and_wait(driver: WebDriver, element: WebElement, timeout: int = 15) -> None:
    """Click something that loads a new page, and wait until the new page has fully loaded.

    Without this, the next line can read the OLD page that is still on screen (a race)."""
    old_page = driver.find_element(By.TAG_NAME, "html")
    element.click()
    WebDriverWait(driver, timeout).until(_page_replaced(old_page))
    WebDriverWait(driver, timeout).until(lambda d: d.execute_script("return document.readyState") == "complete")


def open_add_form(driver: WebDriver, base_url: str) -> None:
    driver.get(f"{base_url}/add")


def fill_task_form(driver: WebDriver, title: str, description: str = "", priority: str = "Medium") -> None:
    title_box = driver.find_element(By.ID, "title")
    title_box.clear()
    title_box.send_keys(title)
    description_box = driver.find_element(By.ID, "description")
    description_box.clear()
    description_box.send_keys(description)
    Select(driver.find_element(By.ID, "priority")).select_by_visible_text(priority)


def add_task(driver: WebDriver, base_url: str, title: str, description: str = "", priority: str = "Medium") -> None:
    """Add a task the way a user does: open the form, fill it in, press the button."""
    open_add_form(driver, base_url)
    fill_task_form(driver, title, description, priority)
    click_and_wait(driver, driver.find_element(By.ID, "submit-button"))


def task_titles(driver: WebDriver) -> list[str]:
    return [cell.text for cell in driver.find_elements(By.CSS_SELECTOR, "tr.task-row .task-title")]


def find_row(driver: WebDriver, title: str) -> WebElement | None:
    """The table row of the task with this exact title on the current page, or None."""
    driver.implicitly_wait(0)  # don't wait 5 s when a task is (correctly) absent
    try:
        for row in driver.find_elements(By.CSS_SELECTOR, "tr.task-row"):
            if row.find_element(By.CSS_SELECTOR, ".task-title").text == title:
                return row
        return None
    finally:
        driver.implicitly_wait(5)


def flash_text(driver: WebDriver) -> str:
    return driver.find_element(By.ID, "flash").text


def total_tasks(driver: WebDriver) -> int:
    """The number in 'Total tasks: N' on the home page."""
    return int(driver.find_element(By.ID, "task-count").text.split(":")[1].strip())
