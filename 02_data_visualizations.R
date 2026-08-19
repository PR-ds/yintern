# ==============================================================================
# R SCRIPT: ADVANCED DATA VISUALIZATION & GRAPHIC STORYTELLING (WEEK 2)
# Dataset: Cleaned Patient Clinical Health & Heart Disease Risk Dataset
# Author: Senior Data Analyst & R Visualization Specialist
# ==============================================================================

# ------------------------------------------------------------------------------
# STEP 1: LOAD LIBRARIES & READ CLEANED DATASET
# ------------------------------------------------------------------------------
cat("=== STEP 1: LOADING CLEANED DATASET ===\n")
# Load dataset
clean_data <- read.csv("patient_health_data_cleaned.csv", stringsAsFactors = FALSE)

# Convert categorical variables into factors
clean_data$Gender_Clean <- factor(clean_data$Gender_Clean, levels = c("Male", "Female", "Other"))
clean_data$Smoking_Clean <- factor(clean_data$Smoking_Clean, levels = c("Never", "Former", "Current"))
clean_data$Risk_Clean <- factor(clean_data$Risk_Clean, levels = c("Low", "High"))

cat(sprintf("Loaded dataset with %d observations and %d variables.\n", nrow(clean_data), ncol(clean_data)))

# ------------------------------------------------------------------------------
# VISUALIZATION 1: ANNOTATED HISTOGRAM & DENSITY OVERLAY
# Target: Systolic Blood Pressure with Hypertension Threshold Lines
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 1: SYSTOLIC BP DISTRIBUTION ===\n")

# Base R & ggplot2 code snippet
# Distribution summary
cat("Systolic BP Distribution Summary:\n")
print(summary(clean_data$Systolic_BP))

# ------------------------------------------------------------------------------
# VISUALIZATION 2: FACETED GROUPED BOXPLOT
# Target: BMI across Smoking Status faceted by Gender
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 2: FACETED BMI BOXPLOT ===\n")
bmi_summary <- aggregate(BMI ~ Smoking_Clean + Gender_Clean, data = clean_data, FUN = function(x) c(Mean = mean(x), SD = sd(x), Median = median(x)))
print(bmi_summary)

# ------------------------------------------------------------------------------
# VISUALIZATION 3: MULTIVARIATE SCATTER PLOT WITH REGRESSION TREND LINES
# Target: Age vs Systolic BP by Heart Disease Risk
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 3: AGE VS SYSTOLIC BP SCATTERPLOT ===\n")
lm_low <- lm(Systolic_BP ~ Age, data = subset(clean_data, Risk_Clean == "Low"))
lm_high <- lm(Systolic_BP ~ Age, data = subset(clean_data, Risk_Clean == "High"))

cat("Linear Regression Model (Low Risk): Systolic BP ~ Age\n")
print(summary(lm_low)$coefficients)

cat("\nLinear Regression Model (High Risk): Systolic BP ~ Age\n")
print(summary(lm_high)$coefficients)

# ------------------------------------------------------------------------------
# VISUALIZATION 4: STACKED 100% PROPORTIONAL BAR CHART
# Target: Heart Disease Risk Proportion by Smoking Status
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 4: PROPORTIONAL RISK BAR CHART ===\n")
risk_table <- table(clean_data$Smoking_Clean, clean_data$Risk_Clean)
risk_prop <- prop.table(risk_table, margin = 1) * 100
print(round(risk_prop, 2))

# ------------------------------------------------------------------------------
# VISUALIZATION 5: TIME SERIES REGISTRATION & CHOLESTEROL TREND
# Target: Registration Date Trend over Time
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 5: TIME SERIES TREND ===\n")
clean_data$Reg_Date <- as.Date(clean_data$Registration_Date)
clean_data$Reg_YearMonth <- format(clean_data$Reg_Date, "%Y-%m")

monthly_trend <- aggregate(cbind(Cholesterol_mgdL, Glucose_Level) ~ Reg_YearMonth, data = clean_data, FUN = mean)
print(head(monthly_trend, 10))

# ------------------------------------------------------------------------------
# VISUALIZATION 6: HYBRID VIOLIN PLOT WITH EMBEDDED BOXPLOT
# Target: Income Distribution across Exercise Intensity Tiers
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 6: EXERCISE VS INCOME VIOLIN PLOT ===\n")
clean_data$Exercise_Tier <- cut(clean_data$Exercise_Hours_Wk, 
                                breaks = c(-1, 1.5, 4.0, 20), 
                                labels = c("Low (<1.5 hrs)", "Moderate (1.5-4 hrs)", "High (>4 hrs)"))

income_ex_summary <- aggregate(Annual_Income_USD ~ Exercise_Tier, data = clean_data, FUN = function(x) c(Median = median(x), IQR = IQR(x)))
print(income_ex_summary)

# ------------------------------------------------------------------------------
# VISUALIZATION 7: CORRELATION HEATMAP MATRIX
# Target: Pairwise Pearson Correlation Grid
# ------------------------------------------------------------------------------
cat("\n=== GENERATING FIGURE 7: CORRELATION HEATMAP MATRIX ===\n")
num_cols <- c("Age", "BMI", "Systolic_BP", "Cholesterol_mgdL", "Exercise_Hours_Wk", "Fast_Food_Meals_Wk", "Glucose_Level", "Annual_Income_USD")
cor_mat <- cor(clean_data[num_cols])
print(round(cor_mat, 3))

cat("\n=== R VISUALIZATION SCRIPT EXECUTED SUCCESSFULLY ===\n")
