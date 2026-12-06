# Installed Streamlit, pandas and pdfplumber - pip install
# streamlit is for the front end
# pandas is for dataframes - reading csv
# pdfplumber is to read uploaded PDF files

import streamlit as st
import pandas as pd
import db, parsers
from categorise import DEFAULT_RULES, categorise, keyword_from, categorise_row

st.set_page_config(page_title="Personal Cashflow", layout = "wide")
db.init_db()
db.seed_rules(DEFAULT_RULES)

CATEGORIES = ["Driving","Family","Food","Health","Income","Insurance","Interest","Investments","Leisure",
              "Muay Thai","Savings","Shopping","Studies","Fitness","Subscriptions","Transport","Travel","HDB"]
NOT_SPENDING = ["Savings", "Income", "Investments", "Interest"]

page = st.sidebar.radio("Go to", ["Import", "Dashboard"])

if page == "Import":
    st.header("Import transactions")
    file = st.file_uploader("Upload a CSV/PDF file", type = ["csv","pdf"])
    if file:
        if file.name.lower().endswith(".pdf"):
            stmt_date = st.date_input("Statement date (closing date printed on PDF doc.)")
            password = st.text.input("PDF Password(default None)", type = "password")
            try:
                df = parsers.parse_card_pdf(file, stmt_date, password or None)
                with st.expander("Show raw text from PDF"):
                    st.expander("\n".join(parsers.pdf_lines(file, password or None)))
            except Exception as e:
                st.error(f"Could not read PDF: {e}")
                st.stop()
            if df.empty():
                st.warning("No transaction lines recognised, open raw text to check if file data is matching expected pattern of app.")
        else:
            raw = pd.read_csv(file)
            raw.columns = raw.columns.str.strip()  
            cols = list(raw.columns)
            c1,c2,c3,c4 = st.columns(4)
            date_col = c1.selectbox("Transaction Date", cols)
            debit_col = c2.selectbox("Debit Amount", cols)
            credit_col = c3.selectbox("Credit Amount", cols)
            desc_col = st.multiselect(
                "Description columns (merge tgt) ",
                cols,
                default=[c for c in cols if "ref" in c.lower()]
            )
            if not desc_col:
                st.warning("Pick at least 1 description column.")
                st.stop()

            df = parsers.standardise(raw, date_col, desc_col, debit_col, credit_col)
        
        rules = db.get_rules()
        df["category"] = [
            categorise_row(d,a,rules)
            for d,a in zip(df["description"], df["amount"])
        ]
        df["source"] = file.name
        original = df["category"].copy()
        
        st.caption("Fix any wrong categories below, then save. Fixes will be persisted.")
        edited = st.data_editor(
            df,
            column_config={"category": st.column_config.SelectboxColumn(options = CATEGORIES)}
        )
        if st.button("Save to history"):
            for _, row in edited[edited["category"] != original].iterrows():
                if row['category'] in NOT_SPENDING:
                    continue
                kw = keyword_from(row["description"])
                if kw:
                    db.save_rule(kw, row["category"])
                db.add_transactions(edited)
                st.success(f"Saved {len(edited)} transactions.")

else: 
    st.header("Dashboard")
    tx = db.load_transactions()
    if tx.empty:
        st.info("No data yet. Import something first.")
    else:
        spend = tx[~tx["category"].isin(NOT_SPENDING)].copy()
        spend["month"] = spend["date"].dt.to_period("M").astype(str)
        pivot = spend.pivot_table(index = "category", columns = "month", 
                                  values = "amount", aggfunc="sum", fill_value=0)
        st.subheader("Spending by category and month")
        st.dataframe(pivot.round(0))
        st.bar_chart(pivot.T)

