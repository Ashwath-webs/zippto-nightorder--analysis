# Zippto Night Owl — submission

## Run dashboard
Python 3.11+ recommended.
```
pip install -r requirements.txt
streamlit run dashboard.py
```
## Run analysis
```
python analysis.py
python extra.py
```
## Contents
- report.pdf and CFO_memo.pdf: decision and evidence
- queries.sql: DuckDB SQL queries
- analysis.py: cleaning and metrics; extra.py: experiment and bonus
- clean_delivered.csv: post-launch delivered orders, with allocated store costs
- audit_results.csv: raw and cleaned counts

Night is 00:00–03:59 IST; launch 28 Sep 2026. Refunds linked to original orders. Fixed store costs allocated by store-night. Dashboard and SQL have not been tested against a deployed environment. See report for assumptions and limitations.
