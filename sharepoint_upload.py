from tkinter import Toplevel, StringVar, messagebox
import tkinter as tk
from tkinter import messagebox
from site_config import SITE_CONFIG
from site_config import folder_cache 
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path
import time
import re
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
import pyautogui

def wait_for_element(
    driver,
    xpath,
    timeout=10
):

    WebDriverWait(
        driver,
        timeout
    ).until(
        lambda d: len(
            d.find_elements(
                By.XPATH,
                xpath
            )
        ) > 0
    )

    return driver.find_elements(
        By.XPATH,
        xpath
    )


def smart_wait(seconds=1):

    time.sleep(seconds)

def get_files_for_site(folder, date_folder, site):

    pdf_folder = Path(folder) / date_folder

    files = []

    for pdf in pdf_folder.glob("*.pdf"):

        if site.upper() in pdf.name.upper():
            files.append(pdf)

    return files

def get_company_from_filename(filename):

    filename = filename.replace(".pdf", "")

    parts = filename.split("-")

    if not parts:
        return ""

    return parts[0].strip()



def extract_date_parts(filename):

    match = re.search(
        r"(\d{2})\.(\d{2})\.(\d{4})",
        filename
    )

    if not match:
        return None

    return {
        "day": int(match.group(1)),
        "month": int(match.group(2)),
        "year": int(match.group(3))
    }

MONTH_NAMES = {
    1: "JANUARY",
    2: "FEBRUARY",
    3: "MARCH",
    4: "APRIL",
    5: "MAY",
    6: "JUNE",
    7: "JULY",
    8: "AUGUST",
    9: "SEPTEMBER",
    10: "OCTOBER",
    11: "NOVEMBER",
    12: "DECEMBER"
}
def get_current_folder_items(driver):

    elements = driver.find_elements(
        By.XPATH,
        "//*[@data-automationid='field-LinkFilename']"
    )

    items = []

    for element in elements:

        try:

            text = element.text.strip()

            if not text:
                continue

            if text == "Name":
                continue

            if text.lower().endswith(".pdf"):
                continue

            items.append(text)

        except Exception:
            pass

    return sorted(set(items))

def detect_subfolders(driver, year, month):

    items = get_current_folder_items(driver)

    for item in items:
        print(item)

    print("==============================")

    year_folder = None

    for item in items:

        if str(year) in item:

            year_folder = item

            print(
                f"Year folder found: {item}"
            )

            break

    month_folder = None

    month_name = MONTH_NAMES[month]

    for item in items:

        item_upper = item.upper()

        if month_name in item_upper:

            month_folder = item

            print(
                f"Month folder found: {item}"
            )

            break

    return year_folder, month_folder

def create_folder(
    driver,
    folder_name
):

    try:

        new_button = wait_for_element(
            driver,
            "//*[contains(text(),'New')]"
        )

        driver.execute_script(
            "arguments[0].click();",
            new_button[0]
        )

        folder_option = wait_for_element(
            driver,
            "//*[contains(text(),'Folder')]"
        )

        driver.execute_script(
            "arguments[0].click();",
            folder_option[0]
        )

        inputs = wait_for_element(
            driver,
            "//input"
        )

        inputs[0].send_keys(
            folder_name
        )

        create_btn = wait_for_element(
            driver,
            "//*[contains(text(),'Create')]"
        )

        driver.execute_script(
            "arguments[0].click();",
            create_btn[0]
        )

        print(
            f"Created folder: {folder_name}"
        )

        wait_for_element(
            driver,
            "//*[@data-automationid='field-LinkFilename']"
        )

        return True

    except Exception as e:

        print(
            f"Create folder failed: {folder_name}"
        )

        print(e)

        return False

def get_pdf_info(pdf):

    company = get_company_from_filename(
        pdf.name
    )

    date_info = extract_date_parts(
        pdf.name
    )

    return (
        company,
        date_info["year"],
        date_info["month"]
    )
def open_site_root(
    driver,
    site
):

    driver.get(
        SITE_CONFIG[site]["pods_url"]
    )

    wait_for_element(
        driver,
        "//*[@data-automationid='field-LinkFilename']"
    )

def get_supplier_folder(
    driver,
    company
):

    if company in folder_cache:

        return folder_cache[company]

    best_folder = find_folder_in_sharepoint(
        driver,
        company
    )

    if best_folder:

        folder_cache[company] = best_folder

    return best_folder

def open_supplier_folder(
    driver,
    company
):

    best_folder = get_supplier_folder(
        driver,
        company
    )

    if not best_folder:
        return False

    return open_folder(
        driver,
        best_folder
    )
def ensure_year_month_folder(
    driver,
    year,
    month
):

    year_folder, month_folder = detect_subfolders(
        driver,
        year,
        month
    )

    if not year_folder:

        create_folder(
            driver,
            year
        )

        year_folder = year

    open_folder(
        driver,
        year_folder
    )

    year_folder, month_folder = detect_subfolders(
        driver,
        year,
        month
    )

    if not month_folder:

        create_folder(
            driver,
            month
        )

        month_folder = month

    open_folder(
        driver,
        month_folder
    )

    return True

def show_upload_status(
    status_label,
    root,
    site,
    company,
    year,
    month,
    pdf_list,
    color="green"
):

    pdf_names = "\n".join(
        pdf.name
        for pdf in pdf_list
    )

    status_label.config(
        fg=color,
        text=(
            f"🟢 Uploading to {site}\n\n"
            f"Supplier: {company}\n"
            f"Folder: {year}/{month}\n\n"
            f"Files:\n{pdf_names}"
        )
    )

    root.update()

def handle_missing_supplier(
    driver,
    company,
    year,
    month,
    pdf_list,
    status_label,
    root
):

    status_label.config(
        fg="orange",
        text=(
            f"⚠ Supplier folder not found\n\n"
            f"{company}\n\n"
            f"Searching for Other..."
        )
    )

    root.update()

    other_folder = get_supplier_folder(
        driver,
        "Other"
    )

    if other_folder:

        print(
            "Using fallback folder: Other"
        )

        open_folder(
            driver,
            other_folder
        )

        ensure_year_month_folder(
            driver,
            year,
            month
        )

    else:

        print(
            "Other folder not found. Uploading to PODs root."
        )

        status_label.config(
            fg="orange",
            text=(
                f"⚠ Supplier folder not found\n\n"
                f"{company}\n\n"
                f"Uploading to PODs root"
            )
        )

        root.update()

        # rămâne în PODs root
        # nu mai deschidem niciun folder

    return upload_files(
        driver,
        pdf_list
    )

def navigate_to_destination(
    driver,
    site,
    company,
    year,
    month
):

    open_site_root(
        driver,
        site
    )

    best_folder = get_supplier_folder(
        driver,
        company
    )

    if not best_folder:
        return False

    open_folder(
        driver,
        best_folder
    )

    ensure_year_month_folder(
        driver,
        year,
        month
    )

    return True

def update_progress(
    progress,
    root,
    current_group,
    total_groups
):

    progress["value"] = (
        current_group / total_groups
    ) * 100

    root.update()

def upload_pods(
    folder,
    date_folder,
    site,
    status_label,
    progress,
    root
):

    files = get_files_for_site(
        folder,
        date_folder,
        site
    )

    count = len(files)

    if count == 0:
        ...
        return

    answer = messagebox.askyesno(
    "Upload PODs",
    f"Found {count} PDF file(s) for {site}.\n\n"
    "Upload them to SharePoint?"
)
    if not answer:
        return

    driver = create_driver()

    groups = group_files_by_destination(
        files
    )

    total_groups = len(groups)

    for current_group, (
        (company, year, month),
        pdf_list
    ) in enumerate(
        groups.items(),
        start=1
    ):

        update_progress(
            progress,
            root,
            current_group,
            total_groups
        )

        show_upload_status(
            status_label,
            root,
            site,
            company,
            year,
            month,
            pdf_list
        )

        if not navigate_to_destination(
            driver,
            site,
            company,
            year,
            month
        ):

            handle_missing_supplier(
                driver,
                company,
                year,
                month,
                pdf_list,
                status_label,
                root
            )

            continue

        upload_files(
            driver,
            pdf_list
        )

    progress["value"] = 100

    messagebox.showinfo(
        "Upload Complete",
        f"{count} file(s) processed for {site}."
    )

    driver.quit()

def normalize_name(name):

    name = name.upper()

    name = name.replace("-", " ")
    name = name.replace("_", " ")

    name = " ".join(name.split())

    return name


def find_best_folder(company, folders):

    company_norm = normalize_name(company)

    for folder in folders:

        folder_norm = normalize_name(folder)

        if company_norm in folder_norm:
            return folder

        if folder_norm in company_norm:
            return folder

    return None

def create_driver():

    profile_path = (
        Path.home() /
        "PODToolProfile"
    )

    options = webdriver.ChromeOptions()

    options.add_argument(
        f"--user-data-dir={profile_path}"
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

    return driver

def get_sharepoint_folders(driver):

    time.sleep(5)

    for i in range(20):

        driver.execute_script(
            """
            const el = document.querySelector('[role="grid"]');
            if (el) {
                el.scrollTop = el.scrollHeight;
            }
            """
        )

        time.sleep(1)

    elements = driver.find_elements(
        By.XPATH,
        "//*[@data-automationid='field-LinkFilename']"
    )

    folders = []

    for element in elements:

        try:

            text = element.text.strip()

            if not text:
                continue

            folders.append(text)

        except Exception:
            continue

    print("\n===== SHAREPOINT FOLDERS =====")

    for folder in folders:
        print(folder)

    print("============================")

    return folders

def open_folder(driver, folder_name):

    elements = driver.find_elements(
        By.XPATH,
        f"//*[text()='{folder_name}']"
    )

    if not elements:
        return False

    elements[0].click()

    time.sleep(3)

    return True


def upload_files(
    driver,
    pdf_list
):

    create_buttons = driver.find_elements(
        By.XPATH,
        "//*[contains(text(),'Create or upload')]"
    )

    if not create_buttons:
        return False

    driver.execute_script(
        "arguments[0].click();",
        create_buttons[0]
    )

    file_upload = wait_for_element(
        driver,
        "//span[contains(.,'Files upload')]"
    )

    if not file_upload:
        return False

    parent = file_upload[0].find_element(
        By.XPATH,
        "./ancestor::*[@role='menuitem'][1]"
    )

    driver.execute_script(
        "arguments[0].click();",
        parent
    )
    print(
        "FILE INPUTS:",
        len(
            driver.find_elements(
                By.XPATH,
                "//input[@type='file']"
            )
        )
    )

    file_inputs = wait_for_element(
        driver,
        "//input[@type='file']"
    )

    if not file_inputs:
        return False

    paths = "\n".join(
        str(pdf)
        for pdf in pdf_list
    )

    print("PATHS:")

    for pdf in pdf_list:
        print(str(pdf))

    print("------------")
    print(paths)
    print("------------")


    file_inputs[0].send_keys(
        paths
    )
    time.sleep(5) #need to modify it is to less
    
    pyautogui.press("esc")

    # driver.switch_to.active_element.send_keys(
    #     Keys.ESCAPE
    # )
    # time.sleep(1)

    # print(
    #     f"INPUT VALUE: {file_inputs[0].get_attribute('value')}"
    # ) comment temporary

    print(
        f"FILES SENT TO SHAREPOINT: {len(pdf_list)}"
    )

    for pdf in pdf_list:
        print(pdf)

    smart_wait()

    return True

def find_folder_in_sharepoint(driver, company):

    containers = driver.execute_script("""
    const result = [];

    document.querySelectorAll('*').forEach(el => {

        if (
            el.scrollHeight > el.clientHeight &&
            el.clientHeight > 100
        ) {

            result.push({
                tag: el.tagName,
                className: el.className,
                clientHeight: el.clientHeight,
                scrollHeight: el.scrollHeight
            });
        }
    });

    return result;
    """)

    # print("\nSCROLLABLE CONTAINERS:")

    # for c in containers:
    #     print(c)

    company_norm = normalize_name(company)

    seen = set()

    for attempt in range(50):

        elements = driver.find_elements(
            By.XPATH,
            "//*[@data-automationid='field-LinkFilename']"
        )

        for element in elements:

            try:

                folder = element.text.strip()

                if not folder:
                    continue

                seen.add(folder)

                folder_norm = normalize_name(folder)

                if company_norm == folder_norm:
                
                    return folder

                if company_norm in folder_norm:
                    print(
                        f"FOUND FOLDER: {folder}"
                    )
                    return folder

                if folder_norm in company_norm:
                    print(
                        f"FOUND FOLDER: {folder}"
                    )
                    return folder

            except Exception:
                continue

        # scroll down
        driver.execute_script("""
            const el = document.querySelector(
            '.scrollableContainerRef_cf28fd46'
            );

            if (el) {
                el.scrollTop += 600;
            }
            """)


        time.sleep(2)

    # print("\nVISIBLE FOLDERS AFTER SCROLL:")

    # for folder in sorted(seen):
    #     print(folder)

    return None

def test_matching():

    folders = [
        "Ahlsell",
        "BMI Suomi Oy",
        "Rudus",
        "Ruskon Betoni",
        "Saint Gobain Oy",
        "Semtu Oy",
        "J_Helaakoski"
    ]

    companies = [
        "BMI Suomi",
        "Saint-Gobain",
        "Semtu",
        "J Helaakoski",
        "Ruskon Betoni"
    ]

    for company in companies:

        folder = find_best_folder(
            company,
            folders
        )

        print(
            f"{company} -> {folder}"
        )

from collections import defaultdict

def group_files_by_destination(files):

    groups = defaultdict(list)

    for pdf in files:

        company = get_company_from_filename(
            pdf.name
        )

        date_info = extract_date_parts(
            pdf.name
        )

        if date_info is None:

            print(
                f"DATE NOT FOUND: {pdf.name}"
            )

            continue

        key = (
            company,
            date_info["year"],
            date_info["month"]
        )

        groups[key].append(pdf)

    return groups

def upload_files(
    driver,
    pdf_list
):

    create_buttons = driver.find_elements(
        By.XPATH,
        "//*[contains(text(),'Create or upload')]"
    )

    if not create_buttons:
        return False

    driver.execute_script(
        "arguments[0].click();",
        create_buttons[0]
    )

    file_upload = wait_for_element(
        driver,
        "//span[contains(.,'Files upload')]"
    )

    parent = file_upload[0].find_element(
        By.XPATH,
        "./ancestor::*[@role='menuitem'][1]"
    )

    driver.execute_script(
        "arguments[0].click();",
        parent
    )

    file_inputs = wait_for_element(
        driver,
        "//input[@type='file']"
    )

    if not file_inputs:
        return False

    paths = "\n".join(
        str(pdf)
        for pdf in pdf_list
    )

    print("PATHS:")
    print(paths)

    file_inputs[0].send_keys(paths)
    time.sleep(2)

    driver.switch_to.active_element.send_keys(
        Keys.ESCAPE
    )

    print(
        f"Started upload of {len(pdf_list)} files"
    )

    time.sleep(5)

    print(
        "Finished waiting"
    )

    return True
