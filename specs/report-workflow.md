# Lucerne Publishing reporting instructions

## Purpose

Produce a September customer account report showing each customer's total sales, returns, and net sales after returns. Include every customer account, even those with no September transactions. Also identify transactions that cannot be matched to a customer account so Finance can investigate them.
## Audience

The report is for the Finance team at Lucerne Publishing. They will use it for their September month-end review, understand each customer's trading activity, discuss performance with account managers, and investigate unmatched transactions or unusual entries.

## Inputs
The data/customer-accounts.csv file contains the customer account list, including each customer's account ID, account type (Retail, Distributor, or Wholesale), and region.

The data/sales-transactions.csv file contains sales and return transactions, including each transaction's ID, customer account ID, transaction date, and amount in US cents. Positive amounts represent sales, while negative amounts represent returns.

## Outputs

TODO: 
The customer account report will be saved as reports/customer-account-report.csv and should contain every customer account, its account ID, account type, region, number of September sales and returns, and net sales in cents. Customers with no September activity must also be included, with their transaction counts and net sales set to zero.

The exceptions report will be saved as reports/exceptions.csv and should contain sales and return transactions whose customer account IDs do not match any account in the customer list. Preserve each transaction's original ID, account ID, date, amount, and sign so Finance can investigate the entries.


## Scope

The report covers transactions dated September 1 through September 30 of the reporting year. All amounts must be handled in US cents, without converting to dollars, to maintain calculation accuracy. Only September transactions and the customer accounts provided in the two source files are included. Transactions from other months are outside the scope of this report.

## Human approval

The business analyst must check and approve the report before the pull request is merged.

------------------------------

## How to prepare the report

**Reporting period**: TODO: Explain which dates belong in this report.

**Sales and returns**: TODO: Explain amounts in cents and how to handle returns.

**Customers**: TODO: Explain how to match customers and include those with no activity.

**Repeated entries**: TODO: Explain when an entry is counted once and when to stop.

## Unmatched customers

**Unmatched entries**: TODO: Explain what to do when a customer cannot be found.

## When to stop

**Problems with the files**: TODO: Explain which problems must stop the work rather than be guessed at.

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
