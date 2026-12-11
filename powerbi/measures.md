# InsightPulse — Power BI DAX Measures

This file documents all DAX measures used in the InsightPulse Power BI dashboard.
These measures are written against the star schema:
- `fact_sales` (grain: one row per invoice line item)
- `dim_date`, `dim_customer`, `dim_product`, `dim_region`, `rfm_analysis`

---

## Table: `_Measures` (dedicated measure table)

All measures are stored in a hidden `_Measures` table to keep the field list clean.

---

## 1. Revenue Measures

### Total Revenue
```dax
Total Revenue = SUM(fact_sales[revenue])
```

### Total Orders
```dax
Total Orders = DISTINCTCOUNT(fact_sales[invoice_no])
```

### Total Customers
```dax
Total Customers = DISTINCTCOUNT(fact_sales[customer_id])
```

### Total Quantity
```dax
Total Quantity = SUM(fact_sales[quantity])
```

### Average Order Value (AOV)
```dax
Average Order Value =
DIVIDE(
    [Total Revenue],
    [Total Orders],
    0
)
```

### Revenue Per Customer
```dax
Revenue Per Customer =
DIVIDE(
    [Total Revenue],
    [Total Customers],
    0
)
```

---

## 2. Time Intelligence Measures

### Revenue Previous Month
```dax
Revenue Previous Month =
CALCULATE(
    [Total Revenue],
    DATEADD(dim_date[full_date], -1, MONTH)
)
```

### Revenue MoM Change
```dax
Revenue MoM Change =
[Total Revenue] - [Revenue Previous Month]
```

### Revenue MoM % Growth
```dax
Revenue MoM % =
DIVIDE(
    [Revenue MoM Change],
    [Revenue Previous Month],
    0
) * 100
```

### Revenue Previous Year
```dax
Revenue Previous Year =
CALCULATE(
    [Total Revenue],
    DATEADD(dim_date[full_date], -1, YEAR)
)
```

### Revenue YoY % Growth
```dax
Revenue YoY % =
DIVIDE(
    [Total Revenue] - [Revenue Previous Year],
    [Revenue Previous Year],
    0
) * 100
```

### Cumulative Revenue (Running Total)
```dax
Cumulative Revenue =
CALCULATE(
    [Total Revenue],
    DATESYTD(dim_date[full_date])
)
```

### Rolling 3-Month Average Revenue
```dax
Rolling 3M Avg Revenue =
CALCULATE(
    [Total Revenue],
    DATESINPERIOD(dim_date[full_date], LASTDATE(dim_date[full_date]), -3, MONTH)
) / 3
```

---

## 3. Customer Measures

### Repeat Customers
```dax
Repeat Customers =
CALCULATE(
    DISTINCTCOUNT(dim_customer[customer_id]),
    dim_customer[is_repeat_customer] = TRUE()
)
```

### One-Time Customers
```dax
One-Time Customers =
CALCULATE(
    DISTINCTCOUNT(dim_customer[customer_id]),
    dim_customer[is_repeat_customer] = FALSE()
)
```

### Repeat Customer Rate %
```dax
Repeat Customer Rate % =
DIVIDE(
    [Repeat Customers],
    [Total Customers],
    0
) * 100
```

### New Customers (by selected period)
```dax
New Customers =
CALCULATE(
    DISTINCTCOUNT(dim_customer[customer_id]),
    FILTER(
        dim_customer,
        MONTH(dim_customer[first_order_date]) = MONTH(MAX(dim_date[full_date]))
        && YEAR(dim_customer[first_order_date]) = YEAR(MAX(dim_date[full_date]))
    )
)
```

### Average Customer Lifetime Value (proxy)
```dax
Avg Customer LTV =
DIVIDE(
    CALCULATE(SUM(dim_customer[total_revenue])),
    [Total Customers],
    0
)
```

---

## 4. Product Measures

### Top N Products Revenue (Parameter)
```dax
Top N Product Revenue =
CALCULATE(
    [Total Revenue],
    TOPN(
        [Top N Parameter],
        ALL(dim_product[stock_code]),
        [Total Revenue]
    )
)
```

### Revenue Share % (of selected context)
```dax
Revenue Share % =
DIVIDE(
    [Total Revenue],
    CALCULATE([Total Revenue], ALL(fact_sales)),
    0
) * 100
```

---

## 5. RFM Measures

### Champions Count
```dax
Champions =
CALCULATE(
    DISTINCTCOUNT(rfm_analysis[customer_id]),
    rfm_analysis[rfm_segment] = "Champions"
)
```

### At Risk Count
```dax
At Risk Customers =
CALCULATE(
    DISTINCTCOUNT(rfm_analysis[customer_id]),
    rfm_analysis[rfm_segment] = "At Risk"
)
```

### Average RFM Score
```dax
Avg RFM Score = AVERAGE(rfm_analysis[rfm_score])
```

---

## 6. Regional Measures

### Top Country Revenue
```dax
Top Country Revenue =
CALCULATE(
    [Total Revenue],
    TOPN(1, ALL(dim_region[country]), [Total Revenue])
)
```

### UK Revenue Share %
```dax
UK Revenue Share % =
DIVIDE(
    CALCULATE([Total Revenue], dim_region[country] = "United Kingdom"),
    CALCULATE([Total Revenue], ALL(dim_region)),
    0
) * 100
```

---

## Notes on Missing Metrics

> [!IMPORTANT]
> The UCI Online Retail II dataset **does not contain cost data**.
> Therefore, the following measures **cannot be calculated** and are excluded from the dashboard:
> - Gross Profit
> - Gross Profit Margin
> - Cost of Goods Sold
> - Net Profit

If cost data becomes available, profit measures can be added as:
```dax
Gross Profit = [Total Revenue] - SUM(fact_sales[cost])
Gross Profit Margin % = DIVIDE([Gross Profit], [Total Revenue], 0) * 100
```

---

## Power BI Data Model Notes

- **Relationships**: All relationships are single-direction, many-to-one from `fact_sales` to dimensions.
- **Filter direction**: All filters flow from dimension → fact (standard star schema).
- **Date table**: `dim_date` is marked as the Date Table using the `full_date` column.
- **No many-to-many**: Avoided by design.

---

## Slicers Used in Dashboard

| Slicer | Table | Column |
|--------|-------|--------|
| Date Range | dim_date | full_date |
| Country/Region | dim_region | country |
| Customer Segment | dim_customer | customer_segment |
| RFM Segment | rfm_analysis | rfm_segment |
| Year | dim_date | year |
| Month | dim_date | month_name |

---

*Generated as part of InsightPulse — End-to-End Business Analytics Platform*
