"""Optional browser test. Set RUN_SELENIUM=1 and start the Flask app first."""
import os
import pytest

@pytest.mark.skipif(os.getenv("RUN_SELENIUM") != "1", reason="Set RUN_SELENIUM=1 to run browser tests")
def test_homepage_title_with_selenium():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    options = Options()
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(os.getenv("APP_URL", "http://127.0.0.1:5000"))
        assert "MediCare" in driver.title
        assert "Clinic care" in driver.page_source
    finally:
        driver.quit()
