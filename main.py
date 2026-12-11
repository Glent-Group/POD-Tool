from pdf_renamer import process_folder
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
from pathlib import Path
from tkcalendar import DateEntry
import os
import re
from sharepoint_upload import upload_pods
from datetime import datetime



def browse_folder():
    folder = filedialog.askdirectory()

    if folder:
        save_folder_var.set(folder)


#-------------------------------------------download_pdfs------------------------------------
def download_pdfs():
    import win32com.client
    from pathlib import Path

    mailbox_name = mailbox_var.get().strip()
    target_date = date_picker.get()
    start_time = start_time_var.get().strip()
    base_folder = save_folder_var.get().strip()
    start_dt = None

    if start_time:
        start_dt = datetime.strptime(
            start_time,
            "%H:%M"
        ).time()

    if not mailbox_name:
        messagebox.showerror(
            "Error",
            "Please enter mailbox."
        )
        return

    if not target_date:
        messagebox.showerror(
            "Error",
            "Please enter date."
        )
        return

    if not base_folder:
        messagebox.showerror(
            "Error",
            "Please select save folder."
        )
        return

    try:

        status_label.config(
            text="🟡 Downloading PDFs..."
        )

        progress.start()

        save_folder = Path(base_folder) / target_date
        save_folder.mkdir(parents=True, exist_ok=True)
        

        status_label.config(text="Connecting to Outlook...")
        root.update()

        outlook = win32com.client.Dispatch("Outlook.Application")
        namespace = outlook.GetNamespace("MAPI")

        mailbox = namespace.Folders[mailbox_name]
        scanner_folder = mailbox.Folders["Scanner Docs"]

        pdf_count = 0

        for item in scanner_folder.Items:

            try:

                if item.Class != 43:
                    continue

                received_date = item.ReceivedTime.strftime("%Y-%m-%d")
                if received_date != target_date:
                    continue

                if start_dt:

                    received_dt = item.ReceivedTime.time()

                    if received_dt < start_dt:
                        continue
                

                for i in range(1, item.Attachments.Count + 1):

                    attachment = item.Attachments.Item(i)

                    if attachment.FileName.lower().endswith(".pdf"):

                        file_path = save_folder / attachment.FileName

                        attachment.SaveAsFile(str(file_path))

                        pdf_count += 1

                        status_label.config(
                            text=f"Downloaded: {pdf_count} PDF(s)"
                        )
                        root.update()

            except Exception:
                pass

        progress.stop()
        status_label.config(
            text=f"✅ Download complete\nPDFs: {pdf_count}"
        )

        messagebox.showinfo(
            "Completed",
            f"{pdf_count} PDF file(s) downloaded."
        )

    except Exception as error:
        progress.stop()

        messagebox.showerror(
            "Error",
            str(error)
        )
def rename_pdfs():

    status_label.config(
        text="🟡 Renaming PDFs..."
    )

    progress.start()

    pdf_folder = (
        Path(save_folder_var.get())
        / date_picker.get()
    )

    process_folder(pdf_folder)

    progress.stop()

    status_label.config(
        text="✅ Rename complete"
    )

    messagebox.showinfo(
        "Complete",
        "PDF processing completed."
    )
root = tk.Tk()
root.title("PODs Tool v1.0")
root.geometry("950x650")
BASE_DIR = Path(__file__).parent

logo = tk.PhotoImage(
    file=BASE_DIR / "glent_logo.png"
)
logo = logo.subsample(2, 2)

logo_label = tk.Label(
    root,
    image=logo
)

logo_label.pack(pady=(10, 5))

title_label = tk.Label(
    root,
    text="POD Tool",
    font=("Segoe UI", 16, "bold")
)

title_label.pack(pady=(0, 10))


# Mailbox

tk.Label(root, text="Mailbox").pack(anchor="w", padx=10)

mailbox_var = tk.StringVar(value="a.stirban@glent.com")

tk.Entry(
    root,
    textvariable=mailbox_var,
    width=50
).pack(padx=10, pady=5)

# Date

date_frame = tk.Frame(root)
date_frame.pack(anchor="w", padx=10, pady=5)

# Date

date_label = tk.Label(
    date_frame,
    text="Date"
)
date_label.grid(row=0, column=0, sticky="w")

date_picker = DateEntry(
    date_frame,
    width=18,
    date_pattern="yyyy-mm-dd"
)
date_picker.grid(row=1, column=0, padx=(0, 20))

# Time

time_label = tk.Label(
    date_frame,
    text="Time"
)
time_label.grid(row=0, column=1, sticky="w")

start_time_var = tk.StringVar(
    value=""
)

time_entry = tk.Entry(
    date_frame,
    textvariable=start_time_var,
    width=10
)
time_entry.grid(row=1, column=1)
# Site

tk.Label(
    root,
    text="Site"
).pack(anchor="w", padx=10)

site_var = tk.StringVar(value="HEL05")

site_dropdown = ttk.Combobox(
    root,
    textvariable=site_var,
    values=[
        "HEL04",
        "HEL05",
        "HEL16",
        "HEL17",
        "HEL18"
    ],
    state="readonly",
    width=18
)

site_dropdown.pack(
    padx=10,
    pady=5
)

site_dropdown.current(1)

# Folder

tk.Label(root, text="Save Folder").pack(anchor="w", padx=10)

#save_folder_var = tk.StringVar(
#    value=r"C:\Scripts\PODTool\Downloads"
#)
save_folder_var = tk.StringVar()

frame = tk.Frame(root)
frame.pack(fill="x", padx=10)

tk.Entry(
    frame,
    textvariable=save_folder_var,
    width=50
).pack(side="left")

tk.Button(
    frame,
    text="Browse",
    command=browse_folder
).pack(side="left", padx=5)

buttons_frame = tk.Frame(root)
buttons_frame.pack(pady=20)

# Download Button

tk.Button(
    buttons_frame,
    text="Download PDFs",
    command=download_pdfs,
    width=15,
    height=2
).grid(row=0, column=0, padx=10)

tk.Button(
    buttons_frame,
    text="Rename PDFs",
    command=rename_pdfs,
    width=15,
    height=2
).grid(row=0, column=1, padx=10)

tk.Button(
    buttons_frame,
    text="Upload PODs",
    command=lambda: upload_pods(
    save_folder_var.get(),
    date_picker.get(),
    site_var.get(),
    status_label,
    progress,
    root
    ),
    height=2,
    width=15
).grid(row=0, column=2, padx=10)

# Status

status_title = tk.Label(
    root,
    text="Status",
    font=("Segoe UI", 10, "bold")
)

status_title.pack()

status_label = tk.Label(
    root,
    text="🟢 Ready",
    justify="left",
    font=("Segoe UI", 10, "bold")
)


status_label.pack(pady=5)

progress = ttk.Progressbar(
    root,
    orient="horizontal",
    length=650,
    mode="determinate"
)

progress.pack(pady=5)
progress["value"] = 0

root.mainloop()