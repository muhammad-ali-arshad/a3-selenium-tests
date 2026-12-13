"""Pages and navigation: does each page load, and do the links go where they should?"""

from selenium.webdriver.common.by import By

from helpers import click_and_wait


def test_01_home_page_loads_with_title(driver, base_url):
    driver.get(base_url)
    assert "TaskBoard" in driver.title


def test_02_home_page_shows_heading_and_task_count(driver, base_url):
    driver.get(base_url)
    assert driver.find_element(By.ID, "page-heading").text == "TaskBoard"
    assert driver.find_element(By.ID, "task-count").text.startswith("Total tasks:")


def test_03_navigation_bar_has_all_links(driver, base_url):
    driver.get(base_url)
    links = {
        "nav-home": "Home",
        "nav-add": "Add Task",
        "nav-about": "About",
    }
    for element_id, text in links.items():
        link = driver.find_element(By.ID, element_id)
        assert link.is_displayed()
        assert link.text == text


def test_04_about_link_opens_about_page(driver, base_url):
    driver.get(base_url)
    click_and_wait(driver, driver.find_element(By.ID, "nav-about"))
    assert driver.current_url.endswith("/about")
    assert driver.find_element(By.ID, "page-heading").text == "About TaskBoard"
    assert "MariaDB" in driver.find_element(By.ID, "about-text").text


def test_05_add_task_link_opens_form_with_all_fields(driver, base_url):
    driver.get(base_url)
    click_and_wait(driver, driver.find_element(By.ID, "nav-add"))
    assert driver.current_url.endswith("/add")
    assert driver.find_element(By.ID, "page-heading").text == "Add Task"
    for field_id in ("title", "description", "priority", "submit-button"):
        assert driver.find_element(By.ID, field_id).is_displayed()


def test_06_unknown_page_shows_not_found(driver, base_url):
    driver.get(f"{base_url}/this-page-does-not-exist")
    assert driver.find_element(By.ID, "page-heading").text == "Page not found"
    click_and_wait(driver, driver.find_element(By.ID, "back-home"))
    assert driver.find_element(By.ID, "page-heading").text == "TaskBoard"


def test_07_health_page_reports_database_up(driver, base_url):
    driver.get(f"{base_url}/health")
    body = driver.find_element(By.TAG_NAME, "body").text
    assert '"database"' in body and '"up"' in body
