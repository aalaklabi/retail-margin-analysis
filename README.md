# Retail Margin Analysis

An executable companion to the [commercial and sales performance case study](https://aalaklabi.com/en/work/sales-and-orders/). The published study is a three-page Power BI report built with Power Query, DAX, and Excel on SQLBI’s generated Contoso data.

## Business question

How much gross profit remains after discounts and cost, and how does it vary by sales channel once amounts are in the same currency?

## Analysis

```mermaid
flowchart LR
    A[Synthetic order lines] --> C[Order-date currency conversion]
    B[Synthetic daily rates] --> C
    C --> D[List sales, discounts, net sales, and cost]
    D --> E[Gross profit and weighted margin by channel]
```

Each order line joins one exchange rate on currency and order date. Converted line values roll up by channel. Gross profit equals net sales less cost. Gross margin divides total gross profit by total net sales. The validation fails if an exchange rate is missing.

**Stack** · SQLite and Python 3 standard library for this companion. Power BI, DAX, Power Query, and Excel for the published report.

## Run the example

```sh
python analyze.py
```

Use Python 3.9 or later. The script runs offline against an in-memory database. The SQL file contains the entire small fixture and the analysis views.

| Channel | Orders | Net sales USD | Gross profit USD | Margin |
| --- | ---: | ---: | ---: | ---: |
| Online | 2 | 204.00 | 90.00 | 44.12% |
| Store | 1 | 150.00 | 30.00 | 20.00% |

The table is the verified output of the **synthetic example**. See the [live report](https://aalaklabi.com/en/work/sales-and-orders/) for the Contoso demonstration and its source. The fixture is generated for this example and omits returns, cancellations, taxes, and fulfillment costs.
