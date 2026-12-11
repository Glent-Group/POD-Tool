import fitz
import os
from pathlib import Path
from suppliers import COMPANIES
import json
from datetime import datetime
import re
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import io

# CONFIGURARE TESSERACT
pytesseract.pytesseract.tesseract_cmd = (
r"C:\Users\a.stirban\AppData\Local\Tesseract-OCR\tesseract.exe"
)

CUSTOM_SUPPLIERS_FILE = "custom_suppliers.json"

try:
    with open(
        CUSTOM_SUPPLIERS_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        custom_suppliers = json.load(f)

        COMPANIES.update(
            custom_suppliers
        )

except Exception:
    pass

# =====================================================
# EXTRAGERE TEXT PDF
# =====================================================

def extract_text_from_pdf(pdf_path):

    try:

        with fitz.open(pdf_path) as pdf:

            for page in pdf:

                text = page.get_text()

                # Stop if useful content is found

                if text.strip():
                    return text

    except Exception as e:

        print(
            f"Error reading PDF: {e}"
        )

    return ""

import fitz
import pytesseract
from PIL import Image
import io

# def extract_text_with_ocr(pdf_path):

#     text = ""

#     try:

#         doc = fitz.open(pdf_path)

#         for page in doc:

#             pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))

#             img_bytes = pix.tobytes("png")

#             image = Image.open(
#                 io.BytesIO(img_bytes)
#             )

#             text += pytesseract.image_to_string(
#                 image,
#                 lang="eng"
#             )

#     except Exception as e:

#         print(f"OCR error: {e}")

#     return text

def extract_text_with_ocr(pdf_path):

    text = ""

    try:

        doc = fitz.open(pdf_path)

        for page in doc:

            pix = page.get_pixmap(
                matrix=fitz.Matrix(3, 3)
            )

            img_bytes = pix.tobytes("png")

            image = Image.open(
                io.BytesIO(img_bytes)
            )

            page_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            company = extract_company(page_text)
            date = extract_delivery_date(page_text)
            site = extract_site(page_text)

            # Stop OCR once enough information is found

            if company != "Unknown" and date:

                return page_text

            text += page_text

    except Exception as e:

        print(f"OCR error: {e}")

    return text

# =====================================================
# COMPANIE
# =====================================================

def extract_company(text):

    text_upper = text.upper()

    for keyword, company_name in sorted(
        COMPANIES.items(),
        key=lambda x: len(x[0]),
        reverse=True
    ):

        if keyword in text_upper:
            return company_name

    from difflib import get_close_matches

    header_text = "\n".join(
        text_upper.splitlines()[:30]
    )

    words = re.findall(
        r"[A-Z0-9&.\-]{3,}",
        header_text
    )

    for word in words:

        matches = get_close_matches(
            word,
            COMPANIES.keys(),
            n=1,
            cutoff=0.85
        )

        if matches:

            return COMPANIES[matches[0]]

    return "Unknown"


def extract_site(text):

    text = text.upper()

    # Corectii OCR generale
    text = text.replace("HELI", "HEL1")
    text = text.replace("HELT", "HEL1")
    text = text.replace("HELI ", "HEL1")
    text = text.replace("HELT ", "HEL1")

    text = text.replace("HELO", "HEL0")
    text = text.replace("HEL O", "HEL0")

    matches = re.findall(
    r"\bHEL[\s\-]*([0-9]{1,2})\b",
    text
    )

    sites = []

    for match in matches:

        try:

            site = f"HEL{int(match):02d}"

            if site not in sites:
                sites.append(site)

        except:
            pass

    # print("SITES FOUND:", sites)
    # Daca a gasit macar unul
    if sites:

        # Prioritizam site-urile reale cunoscute
        preferred = {
            "HEL04",
            "HEL05",
            "HEL16",
            "HEL17",
            "HEL18"
        }

        for site in sites:

            if site in preferred:
                return site

        return sites[0]

    return ""



def normalize_date(date_str):

    formats = [

        "%d.%m.%Y",
        "%d/%m/%Y",
        "%d-%m-%Y",

        "%Y-%m-%d",

        "%d-%b-%y",
        "%d-%b-%Y",

        "%d %b %Y",
        "%d %B %Y",

        "%b %d %Y",
        "%B %d %Y",
    ]

    for fmt in formats:

        try:

            dt = datetime.strptime(
                date_str.strip(),
                fmt
            )

            return dt.strftime(
                "%d.%m.%Y"
            )

        except:
            pass

    return ""


def extract_delivery_date(text):
    
    priority_patterns = [

    r"delivery\s*date\s*[\r\n\s:.-]*"
    r"(\d{1,2}[./-]\d{1,2}[./-]\d{4})",

    r"delivered\s*at\s*place\s*[\r\n\s:.-]*"
    r"(\d{1,2}[./-]\d{1,2}[./-]\d{4})",

    r"date\s*[\r\n\s:.-]*"
    r"(\d{1,2}[./-]\d{1,2}[./-]\d{4})",

    r"toimituspvm\s*[\r\n\s:.-]*"
    r"(\d{1,2}[./-]\d{1,2}[./-]\d{4})",
]

    # Caz normal
    for pattern in priority_patterns:

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:
            return normalize_date(
                match.group(1)
            )

    

    date_patterns = [

    r"\d{1,2}[./-]\d{1,2}[./-]\d{4}",

    r"\d{4}[./-]\d{1,2}[./-]\d{1,2}",

    r"\d{1,2}-[A-Za-z]{3}-\d{2}",
    r"\d{1,2}-[A-Za-z]{3}-\d{4}",

    r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}",

    r"[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4}",
]

    found_dates = []

    for pattern in date_patterns:

        found_dates.extend(
            re.findall(
                pattern,
                text,
                flags=re.IGNORECASE
            )
        )

    parsed_dates = []

    for d in found_dates:

        try:

            dt = datetime.strptime(
                normalize_date(d),
                "%d.%m.%Y"
            )

            parsed_dates.append(dt)

        except Exception:
            pass

    if parsed_dates:

        newest = max(parsed_dates)

        return newest.strftime(
            "%d.%m.%Y"
        )

    return ""


# =====================================================
# INVOICE / DELIVERY / ORDER NUMBER
# =====================================================

def extract_document_number(text):

    patterns = [

        r"invoice\s*number\s*[:\-]?\s*(\d+)",

        r"invoice\s*no\.?\s*[:\-]?\s*(\d+)",

        r"delivery\s*number\s*[:\-]?\s*(\d+)",

        r"order\s*number\s*[:\-]?\s*(\d+)",

        r"laskunumero\s*[:\-]?\s*(\d+)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if match:
            return match.group(1)

    return ""


# =====================================================
# ANALIZA PDF
# =====================================================
def analyze_pdf(pdf_path):

    text = extract_text_from_pdf(pdf_path)

    info = {
        "company": extract_company(text),
        "date": extract_delivery_date(text),
        "site": extract_site(text),
        "number": extract_document_number(text),
        "po": extract_po_number(text)
    }
    

    # Run OCR only if important information is missing

    needs_ocr = (

        not info["date"]

        or not info["site"]

        or info["company"] == "Unknown"
    )

    if needs_ocr:

        print(
            f"OCR fallback: {pdf_path}"
        )

        ocr_text = extract_text_with_ocr(
            pdf_path
        )
        if "unknown" in str(pdf_path).lower():
        
            print("\n===== OCR RESULT =====")
            print(ocr_text[:5000])
            print("======================")

        if info["company"] == "Unknown":

            info["company"] = extract_company(
                ocr_text
            )

        if not info["date"]:

            info["date"] = extract_delivery_date(
                ocr_text
            )

        if not info["site"]:

            info["site"] = extract_site(
                ocr_text
            )

        if not info["number"]:

            info["number"] = extract_document_number(
                ocr_text
            )
        if not info["po"]:

            info["po"] = extract_po_number(
                ocr_text
            )
    info["ocr_text"] = ocr_text if needs_ocr else text

    return info

# =====================================================
# NUME FISIER
# =====================================================

def build_filename(info):

    parts = []

    if info["company"]:
        parts.append(info["company"])

    if info["date"]:
        parts.append(info["date"])

    if info["site"]:
        parts.append(info["site"])

    if (
        info["company"].lower()
        == "ruskon betoni"
    ):

        doc_type, ticket = (
            get_ruskon_document_info(
                info.get(
                    "ocr_text",
                    ""
                )
            )
        )

        if doc_type:
            parts.append(doc_type)

        if ticket:
            parts.append(ticket)

    else:

        if info["po"]:
            parts.append(
                info["po"]
            )

        elif info["number"]:
            parts.append(
                info["number"]
            )

    return "-".join(parts) + ".pdf"


# =====================================================
# REDENUMIRE
# =====================================================

def rename_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    info = analyze_pdf(pdf_path)

    missing_fields = []

    if info["company"] == "Unknown":
        missing_fields.append("Company")

    if not info["date"]:
        missing_fields.append("Date")

    if not info["site"]:
        missing_fields.append("Site")


    if missing_fields:

        print(
            f"\nWARNING: {pdf_path.name}"
        )

        print(
            "Missing:",
            ", ".join(missing_fields)
        )

        print(
            info
        )

    # print("\nDETECTED INFO:")
    # print(info)
    # print()

    # if info["company"] == "Unknown":

    #     from tkinter import simpledialog

    #     supplier = simpledialog.askstring(
    #         "Supplier Not Found",
    #         (
    #             f"Supplier not detected\n\n"
    #             f"{pdf_path.name}\n\n"
    #             f"Please enter supplier name:"
    #         )
    #     )

    #     if supplier:

    #         info["company"] = supplier

    #         save_custom_supplier(
    #             supplier,
    #             supplier
    #         )

    new_filename = build_filename(info)

    new_path = pdf_path.parent / new_filename

    if new_path.exists():
        counter = 1

        while True:

            alternative = (
                pdf_path.parent /
                f"{new_path.stem}_{counter}.pdf"
            )

            if not alternative.exists():
                new_path = alternative
                break

            counter += 1

    os.rename(pdf_path, new_path)

    print(f"\nRedenumit:")
    print(new_path.name)
    return new_path




# =====================================================
# PROCESARE FOLDER
# =====================================================

def process_folder(folder):

    folder = Path(folder)

    pdfs = list(folder.glob("*.pdf"))

    for pdf in pdfs:

        try:

            rename_pdf(pdf)

        except Exception as e:

            print(
                f"Error processing {pdf.name}: {e}"
            )




def extract_text_with_rotations(pdf_path):

    best_text = ""

    try:

        doc = fitz.open(pdf_path)

        for page in doc:

            pix = page.get_pixmap(
                matrix=fitz.Matrix(3, 3)
            )

            img_bytes = pix.tobytes("png")

            image = Image.open(
                io.BytesIO(img_bytes)
            )

            rotations = [
                0,
                90,
                180,
                270
            ]

            for angle in rotations:

                rotated = image.rotate(
                    angle,
                    expand=True
                )

                text = pytesseract.image_to_string(
                    rotated,
                    lang="eng"
                )

                if len(text) > len(best_text):

                    best_text = text

    except Exception as e:

        print(
            f"Rotation OCR error: {e}"
        )

    return best_text

def save_custom_supplier(
    keyword,
    company_name
):

    data = {}

    try:

        with open(
            CUSTOM_SUPPLIERS_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

    except Exception:
        pass

    data[keyword.upper()] = company_name

    with open(
        CUSTOM_SUPPLIERS_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

def get_ruskon_document_info(text):

    ticket_matches = re.findall(
        r"\b\d{8}\b",
        text
    )

    ticket = ""

    if ticket_matches:
        ticket = ticket_matches[0]

    if "PUMPPAUS ILMOITUS" in text.upper():

        return (
            "PumppausIlmoitus",
            ticket
        )
    if "KUORMAKIRJA" in text.upper():
    
            return (
                "Kuormakirja",
                ticket
            )

    return (
        "Ticket",
        ticket
    )

def extract_po_number(text):

    match = re.search(
    r"PO[-\s]*([0-9]{4,})",
    text,
    re.IGNORECASE
)

    if match:

        return f"PO-{match.group(1)}"

    return ""

# =====================================================
# START
# =====================================================

if __name__ == "__main__":

    folder = input(
        "Introdu calea folderului cu PDF-uri:\n"
    ).strip()

    process_folder(folder)