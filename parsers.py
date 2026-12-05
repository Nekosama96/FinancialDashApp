import pandas as pd

def to_number(series):
    """Turn a column of text values from 1,234.56 or ' ' into numbers. Blank values will become 0."""
    cleaned = series.astype(str).str.replace(",","").str.strip()
    return pd.to_numeric(cleaned, errors = "coerce").fillna(0)

def standardise(raw, date_col, desc_col, debit_col, credit_col):
    """Parse Bank CSV transaction logs into fixed columns. Convention: Spending is a positive value."""
    out = pd.DataFrame({
        "date": pd.to_datetime(raw[date_col], format = "%d-%b-%y").dt.strftime("%Y-%m-%d"),
        "description": raw[desc_col].astype(str).str.strip(),
        "amount": to_number(raw[debit_col]) - to_number(raw[credit_col])
    })
    return out[out["amount"] != 0]