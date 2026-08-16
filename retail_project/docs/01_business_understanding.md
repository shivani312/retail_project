# Step 1 — Business Understanding
## Retail Sales Analysis — Fortune 500 Superstore Chain

---

## 1. Business Problem

A national retail chain ("Superstore") sells **Furniture, Office Supplies, and
Technology** products across the US through Consumer, Corporate, and Home
Office segments. Leadership has visibility into top-line revenue but lacks a
unified, data-driven view of **where the company is actually making or
losing money** — by product, region, customer segment, and discount
strategy.

Symptoms driving this project:
- Revenue is growing, but profit growth is inconsistent quarter to quarter.
- Deep discounting is used broadly by the sales team with no visibility into
  its profit impact.
- No standardized KPI reporting exists — Finance, Sales, and Ops each track
  different numbers.
- Customer retention and lifetime value are not measured at all.
- Leadership cannot currently forecast next-quarter sales with any rigor.

## 2. Business Objectives

1. Build a single source of truth for sales, profit, and order KPIs.
2. Identify which products, categories, regions, and segments drive profit
   vs. which erode it.
3. Quantify the relationship between discounting and profitability.
4. Segment customers to prioritize retention and upsell efforts.
5. Build predictive models (sales forecasting, customer segmentation, at-risk
   customer flagging) to move the business from reporting to prediction.
6. Deliver a self-service Power BI dashboard so stakeholders stop relying on
   ad hoc spreadsheet requests.

## 3. Stakeholders

| Stakeholder | Interest |
|---|---|
| CEO / Executive Team | High-level growth, profitability, strategic direction |
| CFO / Finance | Profit margin, cost of discounting, forecast accuracy |
| VP of Sales | Regional/rep performance, discount policy, quota tracking |
| Marketing Director | Customer segmentation, campaign targeting, CLV |
| Regional Sales Managers | Store/region-level performance, local trends |
| Supply Chain / Ops | Shipping mode cost, delivery time, inventory by category |
| Data/Analytics Team | Building and maintaining the reporting infrastructure |

## 4. Business Questions (20+)

**Sales Performance**
1. What are total sales, profit, and order volume by year, quarter, and month?
2. Which product categories and sub-categories generate the most revenue?
3. Which sub-categories are consistently unprofitable?
4. How does sales performance vary by region and state?
5. What is the month-over-month and year-over-year growth rate?
6. Is there seasonality in sales (e.g., holiday spikes)?

**Profitability**
7. What is the overall profit margin, and how does it vary by category?
8. How does discount level correlate with profit?
9. At what discount threshold does an order become unprofitable?
10. Which regions/states have negative profit despite high sales?
11. What percentage of orders are loss-making, and why?

**Customer Analysis**
12. Who are the top 10% of customers by revenue (Pareto analysis)?
13. What is average customer lifetime value by segment?
14. Which customer segment (Consumer/Corporate/Home Office) is most profitable?
15. What is the repeat purchase rate, and how does it differ by segment?
16. Which customers haven't ordered recently and are at risk of churn?

**Product & Operations**
17. Which products have the highest return on discount investment?
18. How does shipping mode affect delivery time and cost?
19. What is the average order value, and how does it vary by segment/region?
20. Which product sub-categories should be discontinued, discounted less, or
    promoted more?
21. Can next quarter's sales be forecast with acceptable accuracy?
22. Can customers be algorithmically segmented (RFM/clustering) for targeted
    marketing?

## 5. Success Metrics

- A single Power BI dashboard adopted by Sales, Finance, and Marketing as
  their primary reporting tool.
- Clear, quantified answer to "does discounting help or hurt profit" with a
  recommended discount ceiling.
- A working customer segmentation model usable by Marketing.
- A sales forecast with documented accuracy (RMSE/MAE) that Finance can use
  in planning.
- A prioritized, ROI-ranked list of 20+ business recommendations.

## 6. Key Performance Indicators (KPIs)

| KPI | Definition | Why it matters |
|---|---|---|
| Total Sales | Sum of Sales | Top-line growth |
| Total Profit | Sum of Profit | Bottom-line health |
| Profit Margin % | Profit / Sales | Efficiency of revenue |
| Average Order Value (AOV) | Sales / Distinct Orders | Basket size trends |
| Order Count | Distinct Order IDs | Demand volume |
| Discount Rate | Avg. Discount | Pricing/promo discipline |
| Customer Retention Rate | Repeat customers / total customers | Loyalty health |
| Customer Lifetime Value (CLV) | Total profit per customer over their history | Who to invest in |
| YoY / MoM Growth % | Period-over-period % change in Sales/Profit | Trend direction |
| Sales per Region/Category | Sales sliced by dimension | Where to focus resources |

---

**Next:** Step 2 — Dataset Understanding & Data Profiling, using the
Superstore-style transactional dataset generated for this project
(`data/superstore_sales.csv`, 9,859 rows × 20 columns, 2021–2024).
