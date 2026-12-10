# Commercial and Sales Performance

**Retail analytics · Power BI, DAX, Power Query, Excel · 2025**

How much of list-price sales remains as gross profit after discounts and cost? This report follows sales, orders, and margin across online and physical channels in SQLBI’s generated Contoso sample.

[Website case study](https://aalaklabi.com/en/work/sales-and-orders/) · [Interactive dashboard](https://aalaklabi.com/dashboards/sales-and-orders/?lang=en)

![Overview of the published Contoso sales dashboard](assets/dashboard.jpg)

## Results and KPI definitions

The source reproduction covers **15,709 orders**, **37,708 lines**, and **118,053 units**. Recomputed net sales are **$30.80 million** and gross profit is **$17.24 million**. The reported Power BI totals differ from the independent Decimal calculation by a few cents at the total level. The reported portfolio figures and the reproduction agree to the precision shown above.

| KPI | Definition |
| --- | --- |
| Orders | Distinct order keys in the current selection |
| List sales and net sales | Quantity × list or net unit price × the order-line USD conversion rate |
| Discount | List sales − net sales |
| Cost of goods | Quantity × unit cost × the USD conversion rate |
| Gross profit and margin | Net sales − cost. Margin divides total gross profit by total net sales. |

## Model and methods

The source grain is one order line, keyed by order ID and line number. Product and store are lookup dimensions. The calendar uses the order date. Online is identified by the dedicated online store label. Distinct orders are non-additive across product categories because an order can span categories.

~~~mermaid
flowchart LR
  A[Contoso sales lines] --> D[2025 line facts in USD]
  B[Store and channel] --> D
  C[Product and category] --> D
  D --> E[Power BI and month-by-channel totals]
~~~

[Data dictionary](DATA.md) · [Processed month-by-channel data](data/sales-by-month-and-channel.csv) · [V1 synthetic SQL companion](analysis.sql)

## Reproduce

Download and extract **csv-100k.7z** from the [SQLBI sample-data release](https://github.com/sql-bi/Contoso-Data-Generator-V2-Data/releases/tag/ready-to-use-data). Run the script with Python 3.10+.

~~~sh
python reproduce.py /path/to/contoso-csv --export reproduced-monthly.csv
~~~

Example measures at line grain:

~~~dax
Net Sales USD = SUMX(Sales, Sales[Quantity] * Sales[NetPrice] * Sales[ExchangeRate])
Cost USD = SUMX(Sales, Sales[Quantity] * Sales[UnitCost] * Sales[ExchangeRate])
Gross Profit USD = [Net Sales USD] - [Cost USD]
Gross Margin = DIVIDE([Gross Profit USD], [Net Sales USD])
~~~

The V1 teaching fixture remains runnable with **python analyze.py**. Contoso is generated training data. Returns and cancellations are outside this analysis. The checked-in dataset contains month-and-channel aggregates only. [SQLBI upstream licence](data/CONTOSO-LICENSE.txt)
