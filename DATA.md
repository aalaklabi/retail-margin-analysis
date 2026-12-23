# Contoso data dictionary and provenance

| Input | Used fields | Grain |
| --- | --- | --- |
| sales.csv | OrderKey, LineNumber, OrderDate, StoreKey, ProductKey, Quantity, UnitPrice, NetPrice, UnitCost, ExchangeRate | Order line. Monetary inputs are in local currency. |
| store.csv | StoreKey, CountryName | Store. Online denotes the digital channel. |
| product.csv | ProductKey, CategoryName | Product |
| data/sales-by-month-and-channel.csv | period (YYYY-MM), channel, orders, lines, quantity, list_usd, net_usd, cost_usd, gross_profit_usd | 24 month/channel groups, aggregated from the original 2025 sample |

The export rounds monetary figures to two decimals per group. Recompute overall totals from the lines for a single rounding step. The script checks line-key uniqueness and source coverage, and stops if required FX or dimensions are missing. It excludes customer attributes.

The reproduction command verifies the SHA-256 of each input before processing the data.

| Verified input | SHA-256 |
| --- | --- |
| sales.csv | c258b1c6b2aafe4ec0aad8eb7320bf976a21e660a6a85dc37c0f99e2b2cc5eda |
| store.csv | 8e1efb4dcd03f89487550ae74f8d20367b42c10adfea3ff7102b56b2b37e9af9 |
| product.csv | 442bd9804dee0f41d6d0a5eeac197bf8c3d2ece6a16d3a7e0414e574994010da |

Source: SQLBI’s generated **csv-100k** release, accessed on 10 December 2026. Its [MIT notice](data/CONTOSO-LICENSE.txt) accompanies the processed CSV. Original project documentation and images have no blanket licence in this repository.
