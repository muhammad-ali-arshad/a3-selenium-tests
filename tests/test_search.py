"""Searching by title and filtering by priority."""

import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from helpers import add_task, click_and_wait, find_row, task_titles


def search(driver, base_url, text="", priority="All priorities"):
    driver.get(base_url)
    box = driver.find_element(By.ID, "search-input")
    box.clear()
    box.send_keys(text)
    Select(driver.find_element(By.ID, "priority-filter")).select_by_visible_text(priority)
    click_and_wait(driver, driver.find_element(By.ID, "search-button"))


def test_19_search_finds_matching_task(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    code = unique_title.split()[-1]          # the random part of the title
    search(driver, base_url, code)
    titles = task_titles(driver)
    assert unique_title in titles
    assert all(code in t for t in titles)


def test_20_search_with_no_match_shows_empty_message(driver, base_url):
    search(driver, base_url, f"no-such-task-{uuid.uuid4().hex}")
    assert driver.find_element(By.ID, "empty-message").text == "No tasks found."


def test_21_filter_by_priority_shows_only_that_priority(driver, base_url, unique_title):
    high, low = unique_title + " high", unique_title + " low"
    add_task(driver, base_url, high, priority="High")
    add_task(driver, base_url, low, priority="Low")
    search(driver, base_url, unique_title.split()[-1], "High")
    assert find_row(driver, high) is not None
    assert find_row(driver, low) is None
    priorities = {cell.text for cell in driver.find_elements(By.CSS_SELECTOR, "tr.task-row .task-priority")}
    assert priorities == {"High"}


def test_22_clear_link_resets_the_search(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    search(driver, base_url, f"no-such-task-{uuid.uuid4().hex}")
    click_and_wait(driver, driver.find_element(By.ID, "clear-search"))
    assert driver.find_element(By.ID, "search-input").get_attribute("value") == ""
    assert find_row(driver, unique_title) is not None
