PRAGMA foreign_keys = ON;

CREATE TABLE fx_rate (
    rate_date TEXT NOT NULL,
    currency TEXT NOT NULL,
    usd_per_unit REAL NOT NULL CHECK (usd_per_unit > 0),
    PRIMARY KEY (rate_date, currency)
);

CREATE TABLE order_line (
    line_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    channel TEXT NOT NULL,
    currency TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_list_price REAL NOT NULL CHECK (unit_list_price >= 0),
    unit_discount REAL NOT NULL CHECK (unit_discount BETWEEN 0 AND unit_list_price),
    unit_cost REAL NOT NULL CHECK (unit_cost >= 0)
);

INSERT INTO fx_rate VALUES
    ('2025-01-08', 'USD', 1.00),
    ('2025-01-08', 'EUR', 1.20),
    ('2025-01-09', 'EUR', 1.10);

INSERT INTO order_line VALUES
    (1, 101, '2025-01-08', 'Online', 'USD', 2, 60, 10, 30),
    (2, 102, '2025-01-08', 'Online', 'EUR', 1, 70, 10, 35),
    (3, 102, '2025-01-08', 'Online', 'USD', 1, 32, 0, 12),
    (4, 103, '2025-01-08', 'Store',  'USD', 2, 80,  5, 60);

CREATE VIEW order_line_usd AS
SELECT
    line.line_id,
    line.order_id,
    line.channel,
    line.quantity * line.unit_list_price * fx.usd_per_unit AS list_sales,
    line.quantity * line.unit_discount * fx.usd_per_unit AS discount,
    line.quantity * line.unit_cost * fx.usd_per_unit AS cost
FROM order_line AS line
LEFT JOIN fx_rate AS fx
  ON fx.rate_date = line.order_date AND fx.currency = line.currency;

CREATE VIEW channel_margin AS
WITH totals AS (
    SELECT channel, COUNT(DISTINCT order_id) AS orders,
           SUM(list_sales) AS list_sales, SUM(discount) AS discounts,
           SUM(list_sales - discount) AS net_sales, SUM(cost) AS cost
    FROM order_line_usd
    WHERE list_sales IS NOT NULL
    GROUP BY channel
)
SELECT channel, orders,
       ROUND(list_sales, 2) AS list_sales_usd,
       ROUND(discounts, 2) AS discounts_usd,
       ROUND(net_sales, 2) AS net_sales_usd,
       ROUND(cost, 2) AS cost_usd,
       ROUND(net_sales - cost, 2) AS gross_profit_usd,
       ROUND(100.0 * (net_sales - cost) / NULLIF(net_sales, 0), 2) AS gross_margin_pct
FROM totals;
