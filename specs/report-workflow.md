# Lucerne Publishing reporting instructions

## Purpose

Produce a September customer account report showing each customer's total sales, returns, and net sales after returns. Include every customer account, even those with no September transactions. Also identify transactions that cannot be matched to a customer account so Finance can investigate them.
## Audience

The report is for the Finance team at Lucerne Publishing. They will use it for their September month-end review, understand each customer's trading activity, discuss performance with account managers, and investigate unmatched transactions or unusual entries.

## Inputs
The data/customer-accounts.csv file contains the customer account list, including each customer's account ID, account type (Retail, Distributor, or Wholesale), and region.

The data/sales-transactions.csv file contains sales and return transactions, including each transaction's ID, customer account ID, transaction date, and amount in US cents. Positive amounts represent sales, while negative amounts represent returns.

## Outputs

The customer account report will be saved as reports/customer-account-report.csv and should contain every customer account, its account ID, account type, region, number of September sales and returns, and net sales in cents. Customers with no September activity must also be included, with their transaction counts and net sales set to zero.

The exceptions report will be saved as reports/exceptions.csv and should contain sales and return transactions whose customer account IDs do not match any account in the customer list. Preserve each transaction's original ID, account ID, date, amount, and sign so Finance can investigate the entries.


## Scope

The report covers transactions dated September 1 through September 30 of the reporting year. All amounts must be handled in US cents, without converting to dollars, to maintain calculation accuracy. Only September transactions and the customer accounts provided in the two source files are included. Transactions from other months are outside the scope of this report.

## Human approval

The business analyst must check and approve the report before the pull request is merged.

------------------------------

## How to prepare the report

Reporting period: Include only transactions dated September 1 through September 30, 2026, inclusive. Exclude all transactions dated before September 1 or after September 30, 2026.

Sales and returns: Use the amount_cents values exactly as provided in the sales file. Positive amounts represent sales and negative amounts represent returns. Calculate net sales by adding all transaction amounts, keeping returns negative. Count returns as entries. Do not convert amounts to dollars or change their signs.

Customers: Match transactions to customers using their account IDs. Include every customer from the customer account file in the customer report, even if they have no September transactions. Set the entry count and net sales to zero for customers without September activity.

Repeated entries: If the same transaction ID appears more than once with identical details, count it only once. If the same transaction ID appears with different details, stop processing and request clarification. Do not choose one version or count conflicting versions.

## Unmatched customers

**Unmatched entries**:  If a transaction's account ID does not appear in the customer account file, include the transaction in reports/exceptions.csv. Preserve its original transaction ID, account ID, date, amount, and sign. Do not guess which customer it belongs to, assign it to another account, or silently discard it. Include unmatched transactions in the overall September reconciliation total.

## When to stop

**Problems with the files**: Stop processing if a transaction amount or date is unreadable, a required value is missing, a customer account ID appears more than once in the customer account file, or the same transaction ID appears with different details. Do not guess or generate partially calculated reports as finished results. Explain which records contain problems and what clarification is required before continuing. Keep the original source files unchanged.

------------------------------

## Expected results

Enter whole numbers in cents, without dollar signs or commas.

| Account ID | Entry count | Net sales in cents |
|------------|-------------|--------------------|
| A100       | TODO        | TODO               |
| A200       | TODO        | TODO               |



| Check                 | Expected amount in cents |
|-----------------------|--------------------------|
| Known customers       | TODO                     |
| Unmatched customers   | TODO                     |
| All September entries | TODO                     |
