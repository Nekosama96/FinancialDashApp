import pandas as pd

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