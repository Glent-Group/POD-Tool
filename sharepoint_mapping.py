from pathlib import Path


def get_company_from_filename(filename):

    parts = filename.replace(".pdf", "").split("-")

    if len(parts) < 3:
        return ""

    return parts[0].strip()


def get_site_from_filename(filename):

    filename = filename.upper()

    if "HEL04" in filename:
        return "HEL04"

    if "HEL05" in filename:
        return "HEL05"

    return None


def preview_upload(folder):

    pdfs = list(Path(folder).glob("*.pdf"))

    print()

    for pdf in pdfs:

        company = get_company_from_filename(
            pdf.name
        )

        site = get_site_from_filename(
            pdf.name
        )

        if not site:
            continue

        print(f"\n{pdf.name}")

        print(
            f"Company: {company}"
        )

        print(
            f"Site: {site}"
        )

        print(
            f"Target Folder: PODs/{company}"
        )