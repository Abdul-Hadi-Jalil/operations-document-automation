import time

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

import requests
import os



BUSINESS_ID = '14769'  # It should be dynamic but for now we are hardcoding it

def get_business_id():
    pass

def download_staff_plans():
    """
    URL of company dashboard screen
    but if user is not logged in when it will
    redirect to Login page
    """
    # step 1: open the url
    driver = webdriver.Chrome()
    driver.get(os.getenv("DASHBOARD_URL"))

    # let the page load for 5 seconds
    time.sleep(5)

    # step 2: check if user is in login screen or dashboard screen
    current_url = driver.current_url

    if "login" in current_url.lower() or "signin" in current_url.lower():
        print("Redirected to login page")
    else:
        print("On dashboard page")

    # step 3: if it is login page then enter the credentials and login
    if "login" in current_url.lower() or "signin" in current_url.lower():
        # wait for the email input field to be present
        wait = WebDriverWait(driver, 10)
        email_input = wait.until(EC.element_to_be_clickable((By.ID, "email")))
        # enter the email
        email_input.send_keys(os.getenv("EMAIL"))

        # wait for the password input field to be present
        password_input = wait.until(EC.element_to_be_clickable((By.ID, "password")))
        # enter the password
        password_input.send_keys(os.getenv("PASSWORD"))

        # wait for the login button to be clickable
        login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
        login_button.click()

    # step 4: click search the business in search bar
    # wait for the dashboard page to load after login
    wait = WebDriverWait(driver, 10)

    business_search_input = wait.until(EC.element_to_be_clickable((By.ID, "business")))
    business_search_input.clear()
    business_search_input.send_keys(BUSINESS_ID)
    print(f"Searching for business with ID: {BUSINESS_ID}")

    time.sleep(2)  # wait for the search results to load

    # step 5: click on the three dots button to open the dropdown menu
    dots_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'button[type="button"][data-id="{BUSINESS_ID}"]')))
    dots_button.click()
    print(f"Clicked on the three dots button for business ID: {BUSINESS_ID}")

    time.sleep(2)  # wait for the dropdown menu to appear

    # step 6: click on the "Export All Staff" button in the dropdown menu
    export_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Export All Staff')]")))
    export_button.click()
    print("Clicked on the export staff button")

    time.sleep(2)

    # click on the export all plans button in the modal
    export_all_plans_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Export All Plans')]")))
    export_all_plans_button.click()
    print("Clicked on the export plans button")

    # step 7: wait for the export to complete and download the file
    # close the browser after the download is complete
    time.sleep(10)

    driver.quit()

if __name__=="__main__":
    download_staff_plans()