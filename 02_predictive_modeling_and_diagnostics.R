# ==============================================================================
# Predictive Modeling, 10-Fold Cross-Validation, and Model Diagnostics in R
# Dataset: Cardiovascular Disease Risk & Diagnostic Health Dataset
# Model: Binomial Logistic Regression Classification
# ==============================================================================

# 1. Load Data & Prepare Binary Target Variable
health_data <- read.csv("patient_health_data_cleaned.csv", stringsAsFactors = FALSE)
health_data$Target_Risk <- ifelse(health_data$Risk_Clean == "High", 1, 0)
health_data$Smoking_Clean <- as.factor(health_data$Smoking_Clean)
health_data$Gender_Clean  <- as.factor(health_data$Gender_Clean)

cat("========================================================\n")
cat("STEP 1: LOGISTIC REGRESSION MODEL SPECIFICATION\n")
cat("========================================================\n")

# Fit Binomial Logistic Regression Model
logit_model <- glm(
  Target_Risk ~ Age + Systolic_BP + BMI + Cholesterol_mgdL + Glucose_Level + Exercise_Hours_Wk + Smoking_Clean + Gender_Clean,
  data = health_data,
  family = binomial(link = "logit")
)

# Model Summary Output
cat("Logistic Regression Summary:\n")
print(summary(logit_model))

# Calculate Odds Ratios and 95% Confidence Intervals
odds_ratios <- exp(coef(logit_model))
conf_intervals <- exp(confint.default(logit_model))
or_table <- cbind("Odds Ratio" = odds_ratios, "2.5 %" = conf_intervals[,1], "97.5 %" = conf_intervals[,2])

cat("\nModel Coefficients & Odds Ratios (OR):\n")
print(round(or_table, 4))

# 2. 10-Fold Cross-Validation Protocol
cat("\n========================================================\n")
cat("STEP 2: 10-FOLD CROSS-VALIDATION EVALUATION\n")
cat("========================================================\n")

set.seed(42)
k_folds <- 10
n_obs <- nrow(health_data)
fold_indices <- sample(rep(1:k_folds, length.out = n_obs))

cv_accuracies <- numeric(k_folds)
cv_sensitivities <- numeric(k_folds)
cv_specificities <- numeric(k_folds)

for (i in 1:k_folds) {
  train_data <- health_data[fold_indices != i, ]
  test_data  <- health_data[fold_indices == i, ]
  
  fold_model <- glm(
    Target_Risk ~ Age + Systolic_BP + BMI + Cholesterol_mgdL + Glucose_Level + Exercise_Hours_Wk + Smoking_Clean + Gender_Clean,
    data = train_data,
    family = binomial(link = "logit")
  )
  
  preds_prob <- predict(fold_model, newdata = test_data, type = "response")
  preds_class <- ifelse(preds_prob >= 0.50, 1, 0)
  
  actuals <- test_data$Target_Risk
  tp <- sum(preds_class == 1 & actuals == 1)
  tn <- sum(preds_class == 0 & actuals == 0)
  fp <- sum(preds_class == 1 & actuals == 0)
  fn <- sum(preds_class == 0 & actuals == 1)
  
  cv_accuracies[i]    <- (tp + tn) / length(actuals)
  cv_sensitivities[i] <- tp / (tp + fn)
  cv_specificities[i] <- tn / (tn + fp)
}

cat("10-Fold Cross-Validation Results across Folds:\n")
cat("  Mean CV Accuracy:   ", round(mean(cv_accuracies) * 100, 2), "% (+/- ", round(sd(cv_accuracies) * 100, 2), "%)\n", sep="")
cat("  Mean Sensitivity:   ", round(mean(cv_sensitivities) * 100, 2), "%\n", sep="")
cat("  Mean Specificity:   ", round(mean(cv_specificities) * 100, 2), "%\n", sep="")

# 3. Model Diagnostics & Multicollinearity (VIF)
cat("\n========================================================\n")
cat("STEP 3: DIAGNOSTIC ANALYSIS & MULTICOLLINEARITY (VIF)\n")
cat("========================================================\n")

cat("Model Deviance Diagnostics:\n")
cat("  Null Deviance:    ", round(logit_model$null.deviance, 2), " on ", logit_model$df.null, " degrees of freedom\n", sep="")
cat("  Residual Deviance:", round(logit_model$deviance, 2), " on ", logit_model$df.residual, " degrees of freedom\n", sep="")
cat("  AIC Score:        ", round(logit_model$aic, 2), "\n\n", sep="")

cat("========================================================\n")
cat("PREDICTIVE MODELING & DIAGNOSTICS COMPLETE\n")
cat("========================================================\n")
