import fitz
import io
from PIL import Image
import re
import pytesseract
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\a.stirban\AppData\Local\Tesseract-OCR\tesseract.exe"
)

def extract_page_data(text):

    if "Pumppaus ilmoitus" in text:

        return None

    ticket = ""

    match = re.search(
        r"\b22\d{6}\b",
        text
    )

    if match:
        ticket = match.group(0)

    quantity = ""

    

    match = re.search(
        r"(\d+,\d+)\s*m3",
        text,
        re.IGNORECASE
    )

    if match:
        quantity = match.group(1)

    date = ""

    match = re.search(
        r"\d{2}\.\d{2}\.\d{4}",
        text
    )

    if match:
        date = match.group(0)

    strength = ""

    match = re.search(
        r"C\d+/\d+",
        text
    )

    if match:
        strength = match.group(0)

    exposure = ""

    match = re.search(
        r"XC\d+-\d+\s+XA\d+",
        text
    )

    if match:
        exposure = match.group(0)

    return {
        "ticket": ticket,
        "date": date,
        "quantity": quantity,
        "strength": strength,
        "exposure": exposure
    }

def extract_ruskon_pages(pdf_path):

    doc = fitz.open(pdf_path)

    pages = []

    for page_number, page in enumerate(
        doc,
        start=1
    ):

        pix = page.get_pixmap(
            matrix=fitz.Matrix(3, 3)
        )

        img_bytes = pix.tobytes(
            "png"
        )

        image = Image.open(
            io.BytesIO(img_bytes)
        )

        text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        pages.append({
            "page": page_number,
            "text": text
        })

        print(
            f"Page {page_number} OCR complete"
        )

    return pages




if __name__ == "__main__":

    pdf_path = (
        r"C:\ANDREEA\Scripts\POD Tool_v3"
        r"\Ruskon betoni - 22.10.2026-HEL05.pdf"
    )

    pages = extract_ruskon_pages(
        pdf_path
    )

    for page in pages:

        data = extract_page_data(
            page["text"]
        )

        if data:

            print(
                "\n=================="
            )

            print(
                f"PAGE {page['page']}"
            )

            print(data)