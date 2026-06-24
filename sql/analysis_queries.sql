-- Customer Retention & Revenue Risk Analysis Queries

-- 1. Executive KPI summary
SELECT *
FROM vw_kpi_summary;

-- 2. Monthly revenue trend
SELECT
    InvoiceMonth,
    total_orders,
    active_customers,
    total_revenue,
    avg_order_value
FROM vw_monthly_revenue
ORDER BY InvoiceMonth;

-- 3. Churn and revenue risk by customer segment
SELECT
    ValueSegment,
    RecencySegment,
    customers,
    churned_customers,
    churn_rate,
    historical_revenue,
    revenue_at_risk_90d
FROM vw_churn_by_segment
ORDER BY revenue_at_risk_90d DESC;

-- 4. Expected revenue at risk by recommended action
SELECT
    RecommendedAction,
    customers,
    avg_churn_probability,
    historical_revenue,
    expected_revenue_at_risk_90d
FROM vw_action_summary
ORDER BY expected_revenue_at_risk_90d DESC;

-- 5. Top priority customers
SELECT
    CustomerID,
    Country,
    ValueSegment,
    RecencySegment,
    ChurnRiskTier,
    RevenueRiskTier,
    RecommendedAction,
    total_revenue,
    churn_probability,
    expected_revenue_at_risk_90d
FROM vw_priority_customers
ORDER BY expected_revenue_at_risk_90d DESC
LIMIT 20;

-- 6. Model performance comparison
SELECT
    Model,
    accuracy,
    precision,
    recall,
    f1,
    roc_auc,
    log_loss
FROM vw_model_performance
ORDER BY roc_auc DESC;

-- 7. Top churn prediction drivers
SELECT
    Feature,
    importance,
    ImportanceType
FROM vw_top_model_drivers
ORDER BY importance DESC;