import pandas as pd
import re
import pdfplumber

def to_number(series):
    """Turn a column of text values from 1,234.56 or ' ' into numbers. Blank values will become 0."""
    cleaned = series.astype(str).str.replace(",","").str.strip()
    return pd.to_numeric(cleaned, errors = "coerce").fillna(0)

def join_text(raw,cols):
    """To merge Transaction Ref Columns of CSV into 1 description column, while skipping blanks."""
    parts = raw[cols].fillna("").astype(str)
    parts = parts.apply(lambda col: col.str.strip())
    joined = parts.apply(lambda row: " ".join(p for p in row if p), axis = 1)
    return joined.str.replace(r"\s+", " ", regex = True)

def standardise(raw, date_col, desc_col, debit_col, credit_col):
    """Parse Bank CSV transaction logs into fixed columns. Convention: Spending is a positive value."""
    out = pd.DataFrame({
        "date": pd.to_datetime(raw[date_col], format = "%d-%b-%y").dt.strftime("%Y-%m-%d"),
        "description": join_text(raw, desc_col),
        "amount": to_number(raw[debit_col]) - to_number(raw[credit_col])
    })
    return out[out["amount"] != 0]

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}

LINE_RE = re.compile(
    r"^(?P<day>\d{1,2})\s+(?P<mon>[A-Za-z]{3})\s+"
    r"(?:\d{1,2}\s+[A-Za-z]{3}\s+)?"
    r"(?P<desc>.+?)\s+"
    r"(?P<amt>\(?[\d,]+\.\d{2}\)?)\s*(?P<cr>CR)?$",
    re.IGNORECASE,
)

def pdf_lines(file, password = None):
    """Return ALL text lines in PDF"""
    if hasattr(file, "seek"):
        file.seek(0)
    lines = []
    with pdfplumber.open(file, password=password) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            lines.extend(text.split("\n"))
    return lines

def parse_card_pdf(file, statement_date, password = None):
    """Parse PDF statement into same cols as CSV - date, amount(spending positive), description."""
    rows = []
    for line in pdf_lines(file, password):
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        month = MONTHS.get(m["mon"].lower())
        if month is None: #ignore lines that do not have matching Month in the row
            continue
        year = statement_date.year - (1 if month > statement_date.month else 0) #Minus 1 when Jan statement contains Dec data
        amount = float(m["amt"].strip("()").replace(",",""))
        if m["cr"] or m["amt"].startswith("("): #remove refunds and repayments
            amount = -amount
        rows.append({
            "date": f"{year}-{month:02d}-{int,(m['day']):02d}",
            "description" : re.sub(r"\s", " ", m["desc"].strip()),
            "amount" : amount,
        })
    return pd.DataFrame(rows, columns=["date", "description", "amount"])