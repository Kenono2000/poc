---
name: ml-best-practices
description: |
  Use this skill for ML tasks: clustering, classification, regression,
  time series forecasting, statistical testing, model comparison, and data analysis.
license: Apache-2.0
metadata:
  version: v1
  publisher: google
---

# ML Best Practices

Quick reference for common ML workflows. Follow the section matching your task.

## Clustering
- Group by features; visualize with histograms/scatterplots.
- Standardize features; use PCA for 2D projection.
- Choose cluster count via silhouette score.

## Time Series Forecasting
- Chronological train/val/test split.
- Check seasonality and stationarity.
- Train multiple models; evaluate with error metrics.

## Classification
- Split into train/val/test sets.
- Handle missing data; encode categorical features.
- Evaluate with confusion matrices.

## Regression
- Split data; handle missing values.
- Train models; visualize actual vs predicted.
- Evaluate error; select optimal model.

## Essential ML Practices
- **Strict Featurization Ordering**: Always split train/test **BEFORE** fitting preprocessing pipelines. Fit pipelines independently on train and test data.
- **Handling Missing or NULL Values**: Always check for and handle missing/NULL values. Decide whether to keep, drop, or impute with a contextually appropriate value, and explain your reasoning.