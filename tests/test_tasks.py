"""Adding, validating, editing, completing and deleting tasks. Each task is saved in the database."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from helpers import add_task, click_and_wait, fill_task_form, find_row, flash_text, open_add_form, total_tasks


def test_08_add_task_shows_success_message(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title, "Created by Selenium")
    assert "Task added successfully." in flash_text(driver)


def test_09_added_task_appears_in_list(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title, "Appears in the list")
    row = find_row(driver, unique_title)
    assert row is not None
    assert row.find_element(By.CSS_SELECTOR, ".task-description").text == "Appears in the list"
    assert row.find_element(By.CSS_SELECTOR, ".task-status").text == "Pending"


def test_10_task_is_saved_in_database_after_reload(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    driver.get(base_url)          # a brand-new page load reads from the database again
    driver.refresh()
    assert find_row(driver, unique_title) is not None


def test_11_total_count_goes_up_by_one_after_adding(driver, base_url, unique_title):
    driver.get(base_url)
    before = total_tasks(driver)
    add_task(driver, base_url, unique_title)
    assert total_tasks(driver) == before + 1


def test_12_selected_priority_is_saved(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title, priority="High")
    row = find_row(driver, unique_title)
    assert row.find_element(By.CSS_SELECTOR, ".task-priority").text == "High"


def test_13_empty_title_shows_validation_error(driver, base_url):
    open_add_form(driver, base_url)
    fill_task_form(driver, "", "No title given")
    click_and_wait(driver, driver.find_element(By.ID, "submit-button"))
    assert "Title is required." in driver.find_element(By.ID, "errors").text
    assert driver.find_element(By.ID, "page-heading").text == "Add Task"


def test_14_too_long_title_shows_validation_error(driver, base_url):
    open_add_form(driver, base_url)
    fill_task_form(driver, "x" * 101)
    click_and_wait(driver, driver.find_element(By.ID, "submit-button"))
    assert "at most 100 characters" in driver.find_element(By.ID, "errors").text


def test_15_edit_form_is_prefilled_with_task_values(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title, "Original description", "Low")
    click_and_wait(driver, find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".edit-link"))
    assert driver.find_element(By.ID, "page-heading").text == "Edit Task"
    assert driver.find_element(By.ID, "title").get_attribute("value") == unique_title
    assert driver.find_element(By.ID, "description").get_attribute("value") == "Original description"
    assert Select(driver.find_element(By.ID, "priority")).first_selected_option.text == "Low"


def test_16_edit_task_updates_title(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    click_and_wait(driver, find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".edit-link"))
    new_title = unique_title + " (edited)"
    fill_task_form(driver, new_title, "Changed by Selenium", "High")
    click_and_wait(driver, driver.find_element(By.ID, "submit-button"))
    assert "Task updated successfully." in flash_text(driver)
    assert find_row(driver, new_title) is not None
    assert find_row(driver, unique_title) is None


def test_17_mark_task_done_changes_status(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    click_and_wait(driver, find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".toggle-button"))
    assert find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".task-status").text == "Done"
    click_and_wait(driver, find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".toggle-button"))
    assert find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".task-status").text == "Pending"


def test_18_delete_task_removes_it_from_list(driver, base_url, unique_title):
    add_task(driver, base_url, unique_title)
    click_and_wait(driver, find_row(driver, unique_title).find_element(By.CSS_SELECTOR, ".delete-button"))
    assert "Task deleted." in flash_text(driver)
    assert find_row(driver, unique_title) is None
