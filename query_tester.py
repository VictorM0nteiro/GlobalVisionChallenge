"""
SQL Query Tester
================
Swap the SQL query in the designated section to test different queries
"""

import json
import sqlite3
import pandas as pd

# =============================================================================
# SETUP: load data and create in-memory database
# =============================================================================

print("loading data...")

with open('accounts_anonymized.json', 'r') as f:
    accounts = json.load(f)

with open('support_cases_anonymized.json', 'r') as f:
    cases = json.load(f)

conn = sqlite3.connect(':memory:')

pd.DataFrame(accounts).to_sql('accounts', conn, index=False)
pd.DataFrame(cases).to_sql('cases', conn, index=False)

print("✅ Banco criado! Tabelas: accounts, cases\n")

# =============================================================================
# QUERY: swap here your SQL query
# =============================================================================

query = """SELECT * FROM cases LIMIT 10; --example query
"""

# =============================================================================
# execute and print results
# =============================================================================

print("Query:")
print(query)
print("\nResult:")
print("-" * 60)

result = pd.read_sql_query(query, conn)
print(result.to_string())

print("-" * 60)
print(f"Total lines: {len(result)}")

conn.close()