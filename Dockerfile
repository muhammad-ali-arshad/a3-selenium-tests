# Test runner image: Python + Selenium + Chromium + ChromeDriver (headless).
# Built and run by the Jenkins pipeline; the results land in /results (mounted from the workspace).
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium chromium-driver fonts-liberation \
 && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER=/usr/bin/chromedriver \
    BASE_URL=http://web:5000

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["pytest", "--junitxml=/results/results.xml", "--html=/results/report.html", "--self-contained-html"]
