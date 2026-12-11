from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
from selenium.webdriver.common.action_chains import ActionChains
from site_config import SITE_CONFIG



def open_folder(driver, folder_name):

    elements = driver.find_elements(
        By.XPATH,
        f"//*[text()='{folder_name}']"
    )

    if not elements:

        print(f"Folder not found: {folder_name}")
        return False

    print(f"Opening folder: {folder_name}")

    elements[0].click()

    time.sleep(5)

    return True

options = webdriver.ChromeOptions()

options.add_argument(
    r"--user-data-dir=C:\ANDREEA\ChromeProfile"
)

options.add_argument(
    "--profile-directory=Default"
)
driver = webdriver.Chrome(
    service=Service(
        ChromeDriverManager().install()
    ),
    options=options
)

driver.maximize_window()
driver.get("https://glentgroup.sharepoint.com")

input(
    "Logheaza-te, bifeaza Stay signed in si apasa Enter..."
)

time.sleep(3)
selected_site = "HEL05"

driver.get(
    SITE_CONFIG[selected_site]["pods_url"]
)

input(
    "Cand se incarca PODs apasa Enter..."
)

elements = driver.find_elements(
    By.XPATH,
    "//*[@role='gridcell']"
)

folders = []

for element in elements:

    text = element.text.strip()

    if not text:
        continue

    if ".pdf" in text.lower():
        continue

    if "days ago" in text.lower():
        continue

    if "august" in text.lower():
        continue

    if "april" in text.lower():
        continue

    if "june" in text.lower():
        continue

    if "may" in text.lower():
        continue

    if text == "Andreea Stirban":
        continue

    if text == "Siyana Boneva":
        continue

    folders.append(text)

print("\nFOLDERS:\n")

for folder in sorted(set(folders)):
    print(folder)

print("\nTEST OPEN FOLDER\n")

open_folder(
    driver,
    "Ruskon Betoni"
)

input(
    "\nVerifica daca s-a deschis folderul Ruskon Betoni si apasa Enter..."
)
buttons = driver.find_elements(
    By.XPATH,
    "//*[contains(text(),'Create or upload')]"
)

print(
    "\nCREATE OR UPLOAD FOUND:",
    len(buttons)
)

for btn in buttons:
    print(btn.text)

if buttons:

    print("\nCLICKING CREATE OR UPLOAD...\n")

    driver.execute_script(
        "arguments[0].click();",
        buttons[0]
    )

    time.sleep(3)

    input(
        "\nVerifica daca s-a deschis meniul Create or upload si apasa Enter..."
    )

file_upload = driver.find_elements(
    By.XPATH,
    "//span[contains(.,'Files upload')]"
)
if file_upload:

    parent = file_upload[0].find_element(
        By.XPATH,
        "./ancestor::*[@role='menuitem'][1]"
    )

    print(
        "\nCLICKING FILES UPLOAD...\n"
    )

    driver.execute_script(
        "arguments[0].click();",
        parent
    )
    time.sleep(3)

    input(
        "\nVerifica daca s-a deschis selectorul de fisiere si apasa Enter..."
    )

print(
    "\nFILES UPLOAD FOUND:",
    len(file_upload)
)

input(
    "\nDaca meniul este deschis apasa Enter..."
)
file_inputs = driver.find_elements(
    By.XPATH,
    "//input[@type='file']"
)

print(
    "\nFILE INPUTS FOUND:",
    len(file_inputs)
)
test_pdf = r"C:\Users\a.stirban\OneDrive - Glent Group\Desktop\PODs\2026-09-08\Ruskon Betoni-04.09.2026-HEL05.pdf"

if file_inputs:

    print(
        "\nUPLOADING TEST FILE...\n"
    )

    file_inputs[0].send_keys(
        test_pdf
    )

    input(
        "\nVerifica daca uploadul a inceput si apasa Enter..."
    )

for i, item in enumerate(file_inputs):

    print(
        f"Input {i}"
    )

    print(
        item.get_attribute("outerHTML")
    )


driver.quit()