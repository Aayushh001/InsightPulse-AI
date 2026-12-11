# Business Insights Report — InsightPulse

**Generated:** 2026-12-01 14:51:31
**Dataset:** UCI Online Retail II (2009–2011)
**Scope:** UK-based e-commerce retailer, international shipping

> [!IMPORTANT]
> All figures below are computed from the actual cleaned dataset.
> No figures are fabricated or estimated.

---

## 1. Executive KPI Summary

| KPI | Value |
|-----|-------|
| Total Revenue | £17,685,460.62 |
| Total Orders | 36,969 |
| Total Customers | 5,878 |
| Unique Products | 4,631 |
| Average Order Value | £478.39 |
| Repeat Customers | 4,255 (72.39%) |

---

## 2. Revenue & Geographic Insights

### 2.1 UK Market Dominance
The United Kingdom accounts for **82.9%** of total revenue (£14,666,669.06),
confirming the dataset represents a predominantly UK-based retailer with significant
international sales.

### 2.2 Top Country by Revenue
**United Kingdom** — £14,666,669.06 total revenue,
33,541 orders, 5,350 customers.

### 2.3 Revenue by Country (Top 5)

| Rank | Country | Revenue (£) | Orders | Customers |
|------|---------|------------|--------|-----------|
| 1 | United Kingdom | £14,666,669.06 | 33,541 | 5,350 |
| 2 | Eire | £621,304.32 | 567 | 5 |
| 3 | Netherlands | £554,230.69 | 228 | 22 |
| 4 | Germany | £430,703.79 | 789 | 107 |
| 5 | France | £355,059.38 | 614 | 95 |

---

## 3. Product Performance

### 3.1 Top Product by Revenue
**22423** — REGENCY CAKESTAND 3 TIER
Revenue: £285,992.35 | Quantity Sold: 24,858

### 3.2 Top 10 Products by Revenue

| Rank | Stock Code | Description | Revenue (£) | Qty Sold |
|------|-----------|-------------|------------|---------|
| 1 | 22423 | REGENCY CAKESTAND 3 TIER | £285,992.35 | 24,858 |
| 2 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | £251,886.61 | 93,577 |
| 3 | 85099B | JUMBO BAG RED RETROSPOT | £170,297.99 | 94,809 |
| 4 | 23843 | PAPER CRAFT , LITTLE BIRDIE | £168,469.60 | 80,995 |
| 5 | M | Manual | £151,951.92 | 9,501 |
| 6 | 84879 | ASSORTED COLOUR BIRD ORNAMENT | £126,704.06 | 79,694 |
| 7 | POST | POSTAGE | £126,563.04 | 5,333 |
| 8 | 47566 | PARTY BUNTING | £103,802.53 | 23,591 |
| 9 | 23166 | MEDIUM CERAMIC TOP STORAGE JAR | £81,416.73 | 77,916 |
| 10 | 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | £79,455.68 | 29,430 |

### 3.3 Pareto / 80-20 Analysis
The top **21.3%** of products (986 products) generate **80%** of total revenue,
consistent with the Pareto principle.

---

## 4. Customer Behavior

### 4.1 Customer Segments

| Segment | Customers | Revenue (£) | Revenue Share % |
|---------|-----------|------------|-----------------|
| High Value | 1,457 | £14,376,572.74 | 81.29% |
| Returning | 2,468 | £2,663,462.66 | 15.06% |
| New | 1,623 | £565,598.77 | 3.2% |
| Low Value | 330 | £79,826.45 | 0.45% |

### 4.2 High Value Customer Concentration
**1,457** High Value customers generate £14,376,572.74,
representing **81.29%** of total revenue — a classic revenue concentration pattern.

### 4.3 Repeat Purchase Rate
**72.39%** of customers made more than one purchase, indicating
strong customer retention for this business model.

---

## 5. RFM Segmentation Results

| Segment | Customers | Total Revenue (£) | Avg Recency (days) | Avg Frequency |
|---------|-----------|------------------|-------------------|--------------|
| Champions | 1,299 | £12,094,729.56 | 20 | 17.1 |
| Loyal Customers | 1,404 | £2,701,035.12 | 71 | 5.4 |
| At Risk | 824 | £1,627,214.86 | 369 | 4.9 |
| Lost Customers | 1,523 | £664,027.20 | 459 | 1.3 |
| Potential Loyalists | 828 | £598,453.88 | 65 | 1.4 |

---

## 6. Key Findings

1. **Revenue is highly concentrated geographically**: 82.9% from the UK alone.
   International markets (Germany, France, Netherlands, etc.) represent growth opportunities.

2. **Product concentration follows Pareto**: Top 21.3% of products = 80% of revenue.
   This suggests potential for SKU rationalization.

3. **Repeat customers are dominant**: 72.39% repeat rate suggests
   the retailer has a loyal customer base.

4. **Average Order Value of £478.39** provides a clear benchmark for revenue optimization through
   upselling and cross-selling strategies.

5. **High Value customers (1,457) drive 81.29% of revenue**: A targeted retention
   program for this segment would have outsized impact.

6. **RFM segmentation reveals actionable cohorts**: Champions and Loyal Customers should receive
   loyalty rewards; At Risk customers require win-back campaigns.

---

## 7. Limitations & Caveats

- **No cost data**: Gross profit and margin cannot be calculated.
- **No product categories**: The raw dataset has no category column. Keyword-based proxy categories were created for analysis.
- **Currency**: All values in GBP. No currency conversion applied for international orders.
- **Returns excluded**: Cancellation records (Invoice starting with 'C') were removed from analysis.
  Return rate cannot be calculated without matched return-to-original-order mapping.
- **Guest purchases excluded**: ~25% of raw rows lacked Customer ID and were excluded.

---

*This report was auto-generated by `src/validation/insights_generator.py`.*
*All metrics are computed from `data/processed/` CSV files.*
