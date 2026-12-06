import pdfplumber
import re

"""Test PDF formatting and what fields to extract"""
PDF_PATH = "statement.pdf"

with pdfplumber.open(PDF_PATH) as pdf:
    print("Pages:", len(pdf.pages))
    for i, page in enumerate(pdf.pages, start=1):
        print(f"---page {i} ---")
        print(page.extract_text())

LINE_RE  = re.compile(
    r"^(?P<day>\d{1,2})\s+(?P<mon>[A-Za-z]{3})\s+"      # 05 SEP
    r"(?:\d{1,2}\s+[A-Za-z]{3}\s+)?"                    # optional second date
    r"(?P<desc>.+?)\s+"                                 # the description
    r"(?P<amt>\(?[\d,]+\.\d{2}\)?)\s*(?P<cr>CR)?$",     # 28.80 or 500.00 CR
    re.IGNORECASE
)