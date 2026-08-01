# expense-api

An expense tracking API, deployed as an AWS Lambda function with Pulumi-managed infrastructure.

## Project layout

- `lambda_handler/` — the API application code
- `infra/` — Pulumi program that provisions the AWS infrastructure

## Design notes

### DynamoDB single-table design

The data store is planned as a single DynamoDB table, with all entities scoped under an account partition.

Base table (`pk` / `sk`):

| Entity   | pk                      | sk                          |
|----------|-------------------------|------------------------------|
| Account  | `ACCOUNT#<account_id>`  | `ACCOUNT#<account_id>`       |
| Category | `ACCOUNT#<account_id>`  | `CATEGORY#<category_id>`     |
| Invoice  | `ACCOUNT#<account_id>`  | `INVOICE#<invoice_id>`       |
| Expense  | `ACCOUNT#<account_id>`  | `EXPENSE#<expense_id>`       |

This gives get-by-id and list-all-of-type-for-account access patterns for free from the base `pk`/`sk`.

Planned global secondary indexes (not yet provisioned — populated by Expense items only, to be added once query patterns need them):

- `gsi1-by-category`: `gsi1pk=CATEGORY#<account_id>#<category_id>`, `gsi1sk=EXPENSE#<date>#<expense_id>`
- `gsi2-by-invoice`: `gsi2pk=INVOICE#<account_id>#<invoice_id>`, `gsi2sk=EXPENSE#<date>#<expense_id>` (sparse — only set when an expense is attached to an invoice)
- `gsi3-by-date`: `gsi3pk=ACCOUNT#<account_id>`, `gsi3sk=EXPENSE#<date>#<expense_id>`
