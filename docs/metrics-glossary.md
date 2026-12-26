# Metrics Glossary

All metrics below are computed from the DuckDB `gold` schema. Because the source is a historical public dataset (Brazilian E-Commerce by Olist), item price sums are labeled `item_gmv` / `order_items_gmv` rather than net accounting revenue.

| Metric | Business Definition | SQL Calculation | Grain | Status / Null Handling & Limitations |
| :--- | :--- | :--- | :--- | :--- |
| `order_count` | Total distinct orders placed. | `COUNT(*)` from `gold.fct_orders` | Order | Includes all order statuses (`delivered`, `canceled`, `shipped`, etc.). |
| `delivered_order_count` | Orders successfully delivered to customers. | `COUNT(*) FILTER (WHERE order_status = 'delivered')` | Order | Excludes non-delivered statuses. |
| `cancelled_order_count` | Orders marked as canceled. | `COUNT(*) FILTER (WHERE order_status = 'canceled')` | Order | Uses Olist's `canceled` spelling. |
| `gmv` (`order_items_gmv`) | Gross merchandise value of ordered items (excluding freight). | `SUM(order_items_gmv)` on `gold.fct_orders` or `SUM(item_price)` on `gold.fct_order_items` | Order / Item | Does not deduct refunds or cancellations unless filtered by `order_status`. |
| `order_payment_value` | Total payment value recorded across payment methods. | `SUM(order_payment_value)` on `gold.fct_orders` | Order | May differ slightly from `item_price + freight_value` due to vouchers/installments. |
| `aov` | Average order value (items GMV per order). | `AVG(order_items_gmv)` (or `SUM(order_items_gmv) / NULLIF(COUNT(*), 0)`) | Order | Orders with 0 items contribute `0.00` via `COALESCE`; filter `order_items_gmv > 0` if excluding empty orders. |
| `items_sold` | Total number of order line items. | `COUNT(*)` from `gold.fct_order_items` | Order Item | Each `order_item_id` row counts as 1 item unit. |
| `average_delivery_days` | Average days from purchase to customer delivery. | `AVG(delivery_days)` on `gold.fct_orders` where `delivery_days IS NOT NULL` | Order | Null for non-delivered orders; excluded automatically by `AVG`. |
| `late_delivery_rate` | Share of delivered orders arriving after estimated date. | `AVG(CASE WHEN is_late_delivery THEN 1.0 ELSE 0.0 END)` where `is_late_delivery IS NOT NULL` | Order | Computed only on orders with both actual and estimated delivery timestamps. |
| `average_review_score` | Mean customer review score (1–5). | `AVG(review_score)` on `gold.fct_reviews` | Review | Only orders with submitted reviews are included. |
