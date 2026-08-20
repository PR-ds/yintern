# ==============================================================================
# Statistical Analysis & Hypothesis Testing in R
# Dataset: Cardiovascular Disease Risk & Diagnostic Health Dataset
# Author: Lead Data Scientist / Antigravity AI
# ==============================================================================

# Load Required Libraries
suppressPackageStartupMessages({
  library(stats)
  library(graphics)
  library(grDevices)
})

# 1. Dataset Loading and Inspection
cat("========================================================\n")
cat("STEP 1: DATASET LOADING & SUMMARY STATISTICS\n")
cat("========================================================\n")

dataset_path <- "patient_health_data_cleaned.csv"
health_data <- read.csv(dataset_path, stringsAsFactors = FALSE)

cat("Dataset Dimensions:", nrow(health_data), "rows x", ncol(health_data), "columns\n\n")
cat("Structure of Cleaned Dataset:\n")
str(health_data)

cat("\nSummary Statistics of Quantitative Variables:\n")
print(summary(health_data[, c("Age", "Systolic_BP", "BMI", "Cholesterol_mgdL", "Glucose_Level", "Exercise_Hours_Wk")]))

# 2. Exploratory Statistical Analysis & Distribution Assessment
cat("\n========================================================\n")
cat("STEP 2: NORMALITY TESTING & DISTRIBUTION ANALYSIS\n")
cat("========================================================\n")

# Shapiro-Wilk Test for Normality on Systolic BP
shapiro_sysbp <- shapiro.test(health_data$Systolic_BP)
cat("Shapiro-Wilk Normality Test (Systolic BP):\n")
cat("  Statistic (W):", round(shapiro_sysbp$statistic, 5), "\n")
cat("  p-value:", format.pval(shapiro_sysbp$p.value, digits = 5), "\n\n")

# Kolmogorov-Smirnov Test for Normality on BMI
ks_bmi <- ks.test(health_data$BMI, "pnorm", mean = mean(health_data$BMI), sd = sd(health_data$BMI))
cat("Kolmogorov-Smirnov Test (BMI vs Normal Distribution):\n")
cat("  Statistic (D):", round(ks_bmi$statistic, 5), "\n")
cat("  p-value:", format.pval(ks_bmi$p.value, digits = 5), "\n\n")

# 3. Formal Hypothesis Testing
cat("========================================================\n")
cat("STEP 3: FORMAL HYPOTHESIS TESTING\n")
cat("========================================================\n")

# Hypothesis Test 1: Independent Samples t-Test (Systolic BP by Risk Group)
# H0: Mean Systolic BP is equal between High Risk and Low Risk groups (mu_high = mu_low)
# H1: Mean Systolic BP is significantly higher in High Risk group (mu_high > mu_low)

high_risk_sys <- health_data$Systolic_BP[health_data$Risk_Clean == "High"]
low_risk_sys  <- health_data$Systolic_BP[health_data$Risk_Clean == "Low"]

t_test_results <- t.test(high_risk_sys, low_risk_sys, alternative = "greater", var.equal = FALSE)
cat("--- Hypothesis Test 1: Welch Two-Sample t-Test ---\n")
cat("Null Hypothesis H0: mu_HighRisk - mu_LowRisk <= 0\n")
cat("Alt Hypothesis H1: mu_HighRisk - mu_LowRisk > 0\n")
cat("  t-Statistic:", round(t_test_results$statistic, 4), "\n")
cat("  Degrees of Freedom (df):", round(t_test_results$parameter, 2), "\n")
cat("  p-value:", format.pval(t_test_results$p.value, digits = 6), "\n")
cat("  95% Confidence Interval:", round(t_test_results$conf.int[1], 3), "to Inf\n")
cat("  Sample Means: High Risk =", round(t_test_results$estimate[1], 2), "| Low Risk =", round(t_test_results$estimate[2], 2), "\n\n")

# Hypothesis Test 2: Pearson's Chi-Square Test of Independence
# H0: Smoking Status and Heart Disease Risk are independent
# H1: Smoking Status and Heart Disease Risk are significantly associated

contingency_table <- table(health_data$Smoking_Clean, health_data$Risk_Clean)
chisq_results <- chisq.test(contingency_table)

cat("--- Hypothesis Test 2: Chi-Square Test of Independence ---\n")
cat("Contingency Table (Smoking Status vs Heart Disease Risk):\n")
print(contingency_table)
cat("\nTest Results:\n")
cat("  Chi-Square Statistic (X-squared):", round(chisq_results$statistic, 4), "\n")
cat("  Degrees of Freedom (df):", chisq_results$parameter, "\n")
cat("  p-value:", format.pval(chisq_results$p.value, digits = 6), "\n\n")

# 4. Correlation Analysis
cat("========================================================\n")
cat("STEP 4: MULTIVARIATE CORRELATION ANALYSIS\n")
cat("========================================================\n")

quant_vars <- health_data[, c("Age", "Systolic_BP", "BMI", "Cholesterol_mgdL", "Glucose_Level", "Exercise_Hours_Wk")]
pearson_corr <- cor(quant_vars, method = "pearson")
cat("Pearson Correlation Matrix:\n")
print(round(pearson_corr, 3))

cat("\n========================================================\n")
cat("HYPOTHESIS TESTING & EXPLORATORY ANALYSIS COMPLETE\n")
cat("========================================================\n")
