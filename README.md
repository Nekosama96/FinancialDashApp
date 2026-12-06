# FinancialDashApp
This is a work in progress. But it aims to be a financial app + dashboard that makes tracking finances simpler, quicker with less decisions chokepoints.
Ideally, it would accept CSV and PDF files, read them and categorise them. Some transactions can be vague and need to be manually logged. These logs should be remembered for the next iteration of files.
Additionally, it should also have a dashboard view to provide some basic insights. What are the biggest categories, biggest amount, biggest variances from set budget or MoM variances.
Beyond this, it should be able to provide recommendations if a transaction would exceed my budget. Answering "Can I afford this? How much do I need to save per month to afford this? When can I afford it?"

Some notes to keep in mind before running code:

1. Activate VM -> python -m venv .venv

2. Ensure necessary libraries are imported -> pip install streamlit pandas pdfplumber 
