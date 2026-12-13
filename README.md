# TaskBoard Selenium tests (DevOps Assignment 3, tests)

22 automated UI tests for the TaskBoard app, written in **Python** with **Selenium** and **pytest**,
running **headless Chrome** inside a Docker container.

| File | Tests |
|---|---|
| `tests/test_pages.py` | 1-7: page title, heading and count, navigation links, About page, Add form fields, 404 page, health page |
| `tests/test_tasks.py` | 8-18: add task + message, task in list, saved after reload, count +1, priority saved, empty-title error, too-long-title error, edit form prefilled, edit updates, mark done/undo, delete |
| `tests/test_search.py` | 19-22: search finds a task, no-match message, filter by priority, clear search |

Each test creates its own tasks with a random title, so tests never depend on each other.

## How it runs in Jenkins
```bash
docker build -t a3-selenium-tests .
docker run --rm --network a3_default --shm-size=1g \
  -e BASE_URL=http://web:5000 -v "$PWD/results:/results" a3-selenium-tests
```
The image (`Dockerfile`) is `python:3.12-slim` + `chromium` + `chromium-driver` + the Python
packages in `requirements.txt`. Results: `results/results.xml` (JUnit, read by Jenkins) and
`results/report.html` (emailed).

## Run on your own computer
```bash
pip install -r requirements.txt
BASE_URL=http://<EC2-IP>:8090 pytest
```
