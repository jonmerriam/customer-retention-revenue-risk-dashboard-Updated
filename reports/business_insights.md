# Business Insights Report

## Project Objective

This project analyzes customer retention and revenue risk for an online retail business using transaction-level purchase history. The goal is to identify customers most likely to churn within a 90-day window, estimate expected revenue exposure, and recommend targeted retention actions.

## Dataset Summary

The analysis uses the UCI Online Retail II dataset, which contains historical e-commerce transactions from a UK-based online retailer from December 2009 through December 2011.

After cleaning the data, the project included:

* 805,549 valid purchase transactions
* 5,281 customer-level records used for churn modeling
* Approximately $17.74M in cleaned transaction revenue
* 36,969 unique invoices

## Churn Definition

Because the dataset does not include a pre-built churn label, churn was engineered from transaction behavior.

A customer was labeled as churned if they purchased before the cutoff date but did not make another purchase in the following 90 days.

This approach better reflects a real business analytics workflow because churn had to be defined from customer behavior instead of relying on a pre-labeled target column.

## Model Performance

Two models were evaluated: Logistic Regression and Random Forest.

The Random Forest model performed best:

* Accuracy: 75.6%
* Precision: 78.0%
* Recall: 79.3%
* F1 Score: 78.7%
* ROC-AUC: 81.7%
* Log Loss: 0.521

Recall was especially important because the business goal is to identify customers likely to churn so retention actions can be taken before revenue is lost.

## Key Churn Drivers

The strongest predictors of churn were customer behavior and purchase patterns, including:

* Orders per month
* Recency of last purchase
* Revenue per month
* Purchase cadence
* Total items purchased
* Total revenue
* Total orders

These drivers make business sense because customers who purchase less frequently, have longer gaps between purchases, or show declining engagement are more likely to become inactive.

## Revenue Risk Findings

The model estimated expected revenue at risk by combining churn probability with each customer's estimated 90-day revenue exposure.

The dashboard identified several important action groups:

* Monitor high-value accounts
* Priority retention outreach
* Reactivation campaigns
* Standard lifecycle marketing

The largest expected revenue risk came from high-value customers who were not always the highest churn-probability customers. This shows why ranking customers by churn probability alone is not enough. A better business strategy considers both churn likelihood and revenue impact.

## Recommended Business Actions

1. Prioritize high-value customers with meaningful expected revenue exposure, even if their churn probability is moderate.
2. Use reactivation campaigns for dormant customers with high predicted churn risk.
3. Monitor valuable accounts that generate high revenue but show declining purchase activity.
4. Use lifecycle marketing for lower-risk customers to maintain engagement at scale.
5. Track retention performance monthly and update churn scores as new transactions become available.

## Business Impact

This project turns raw transaction data into an actionable customer retention system. Instead of only predicting churn, the analysis connects churn risk to revenue impact and recommends specific business actions for different customer segments.
