import pandas as pd
import os

folder = "data/raw"

files = os.listdir(folder)
files.sort()  # so it goes 01, 02, 03... in order

# we will save everything into this list, then write to a report file at the end
report = []

for file in files:
    if file.endswith(".csv"):
        print("=" * 50)
        print("File:", file)
        report.append("=" * 50)
        report.append("File: " + file)

        df = pd.read_csv(os.path.join(folder, file))

        print("\nShape:")
        print(df.shape)
        report.append("\nShape:")
        report.append(str(df.shape))

        print("\nData Types:")
        print(df.dtypes)
        report.append("\nData Types:")
        report.append(str(df.dtypes))

        print("\nFirst 5 Rows:")
        print(df.head())
        report.append("\nFirst 5 Rows:")
        report.append(str(df.head()))

        print("\nMissing Values:")
        print(df.isnull().sum())
        report.append("\nMissing Values:")
        report.append(str(df.isnull().sum()))

        print("\nDuplicate Rows:")
        print(df.duplicated().sum())
        report.append("\nDuplicate Rows:")
        report.append(str(df.duplicated().sum()))

        print("=" * 50)

        # save fund_master and nav_history separately, we need them for later
        if file == "01_fund_master.csv":
            fund_master = df
        if file == "02_nav_history.csv":
            nav_history = df

# Task 6 - explore fund master
print("\n\nFUND MASTER EXPLORATION")
report.append("\n\nFUND MASTER EXPLORATION")

print("Columns:", list(fund_master.columns))
report.append("Columns: " + str(list(fund_master.columns)))

print("\nUnique Fund Houses:")
print(fund_master["fund_house"].unique())
report.append("\nUnique Fund Houses:")
report.append(str(fund_master["fund_house"].unique()))

print("\nUnique Categories:")
print(fund_master["category"].unique())
report.append("\nUnique Categories:")
report.append(str(fund_master["category"].unique()))

print("\nUnique Sub-Categories:")
print(fund_master["sub_category"].unique())
report.append("\nUnique Sub-Categories:")
report.append(str(fund_master["sub_category"].unique()))

print("\nUnique Risk Categories:")
print(fund_master["risk_category"].unique())
report.append("\nUnique Risk Categories:")
report.append(str(fund_master["risk_category"].unique()))

# Task 7 - validate AMFI codes
print("\n\nAMFI CODE VALIDATION")
report.append("\n\nAMFI CODE VALIDATION")

fund_master_codes = set(fund_master["amfi_code"].astype(str))
nav_history_codes = set(nav_history["amfi_code"].astype(str))

missing = fund_master_codes - nav_history_codes

print("Total codes in fund_master:", len(fund_master_codes))
print("Total codes in nav_history:", len(nav_history_codes))
print("Codes missing from nav_history:", missing)

report.append("Total codes in fund_master: " + str(len(fund_master_codes)))
report.append("Total codes in nav_history: " + str(len(nav_history_codes)))
report.append("Codes missing from nav_history: " + str(missing))

# save everything to a report file
with open("reports/data_quality_summary.txt", "w") as f:
    for line in report:
        f.write(line + "\n")

print("\nReport saved to reports/data_quality_summary.txt")
# Extra check - do investor_transactions codes match fund_master?
investor_transactions = pd.read_csv("data/raw/08_investor_transactions.csv")
transaction_codes = set(investor_transactions["amfi_code"].astype(str))
fund_master_codes = set(fund_master["amfi_code"].astype(str))

unknown_codes = transaction_codes - fund_master_codes
print("\nTransaction codes NOT in fund_master:", unknown_codes)
print("Number of unknown codes:", len(unknown_codes))