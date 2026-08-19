# ==============================================================================
# R SCRIPT: DATA CLEANING, PREPROCESSING & EXPLORATORY DATA ANALYSIS (EDA)
# Dataset: Patient Clinical Health & Heart Disease Risk Dataset
# Author: Senior Data Analyst & R Specialist
# ==============================================================================

# ------------------------------------------------------------------------------
# STEP 1: LOAD LIBRARIES & READ RAW DATASET
# ------------------------------------------------------------------------------
cat("=== STEP 1: LOADING RAW DATASET ===\n")
raw_data <- read.csv("patient_health_data_raw.csv", stringsAsFactors = FALSE)

# Structural overview
cat("\n--- Structure of Raw Data (str) ---\n")
str(raw_data)

cat("\n--- Summary of Raw Data (summary) ---\n")
summary(raw_data)

# Missing Values Count
missing_summary <- colSums(is.na(raw_data))
cat("\n--- Missing Value Count per Variable ---\n")
print(missing_summary)

# ------------------------------------------------------------------------------
# STEP 2: STRING STANDARDIZATION & CATEGORICAL ENCODING
# ------------------------------------------------------------------------------
cat("\n=== STEP 2: CATEGORICAL CLEANING & ENCODING ===\n")
clean_data <- raw_data

# Clean Gender
clean_data$Gender_Clean <- trimws(clean_data$Gender)
clean_data$Gender_Clean[clean_data$Gender_Clean %in% c("M", "Male", "male")] <- "Male"
clean_data$Gender_Clean[clean_data$Gender_Clean %in% c("F", "Female", "female")] <- "Female"
clean_data$Gender_Clean[clean_data$Gender_Clean == "Other"] <- "Other"

# Clean Smoking_Status
clean_data$Smoking_Clean <- trimws(clean_data$Smoking_Status)
clean_data$Smoking_Clean[tolower(clean_data$Smoking_Clean) == "never"] <- "Never"
clean_data$Smoking_Clean[tolower(clean_data$Smoking_Clean) == "former"] <- "Former"
clean_data$Smoking_Clean[tolower(clean_data$Smoking_Clean) %in% c("current", "smoker")] <- "Current"

# Clean Heart_Disease_Risk (Target)
clean_data$Risk_Clean <- trimws(as.character(clean_data$Heart_Disease_Risk))
clean_data$Risk_Clean[clean_data$Risk_Clean %in% c("High", "1")] <- "High"
clean_data$Risk_Clean[clean_data$Risk_Clean %in% c("Low", "0")] <- "Low"

# ------------------------------------------------------------------------------
# STEP 3: MISSING VALUE IMPUTATION
# ------------------------------------------------------------------------------
cat("\n=== STEP 3: MISSING VALUE IMPUTATION ===\n")
# Function for Mode Imputation
get_mode <- function(v) {
  uniqv <- unique(na.omit(v))
  uniqv[which.max(tabulate(match(v, uniqv)))]
}

# Mode Imputation for Categorical
clean_data$Gender_Clean[is.na(clean_data$Gender_Clean)] <- get_mode(clean_data$Gender_Clean)
clean_data$Smoking_Clean[is.na(clean_data$Smoking_Clean)] <- get_mode(clean_data$Smoking_Clean)
clean_data$Risk_Clean[is.na(clean_data$Risk_Clean)] <- get_mode(clean_data$Risk_Clean)

# Median Imputation for Skewed Continuous Numerical
num_vars <- c("Age", "BMI", "Systolic_BP", "Cholesterol_mgdL", "Exercise_Hours_Wk", "Fast_Food_Meals_Wk", "Glucose_Level", "Annual_Income_USD")

# First fix invalid negative values in Age
clean_data$Age[clean_data$Age < 0] <- NA

for (col in num_vars) {
  med_val <- median(clean_data[[col]], na.rm = TRUE)
  clean_data[[col]][is.na(clean_data[[col]])] <- med_val
  cat(sprintf("Imputed NA values in %s with median = %.2f\n", col, med_val))
}

# ------------------------------------------------------------------------------
# STEP 4: OUTLIER DETECTION & WINSORIZATION (CAPPING)
# ------------------------------------------------------------------------------
cat("\n=== STEP 4: OUTLIER DETECTION & TREATMENT ===\n")

winsorize <- function(x, low_p = 0.01, high_p = 0.99) {
  q <- quantile(x, probs = c(low_p, high_p), na.rm = TRUE)
  x[x < q[1]] <- q[1]
  x[x > q[2]] <- q[2]
  return(x)
}

for (col in c("Age", "BMI", "Systolic_BP", "Cholesterol_mgdL", "Glucose_Level")) {
  iqr_val <- IQR(clean_data[[col]])
  q25 <- quantile(clean_data[[col]], 0.25)
  q75 <- quantile(clean_data[[col]], 0.75)
  outliers_count <- sum(clean_data[[col]] < (q25 - 1.5 * iqr_val) | clean_data[[col]] > (q75 + 1.5 * iqr_val))
  cat(sprintf("Variable %s has %d IQR outliers. Applying Winsorization...\n", col, outliers_count))
  clean_data[[col]] <- winsorize(clean_data[[col]])
}

# ------------------------------------------------------------------------------
# STEP 5: FEATURE NORMALIZATION & MIN-MAX SCALING
# ------------------------------------------------------------------------------
cat("\n=== STEP 5: FEATURE NORMALIZATION ===\n")
min_max_scale <- function(x) {
  return ((x - min(x)) / (max(x) - min(x)))
}

z_score_scale <- function(x) {
  return ((x - mean(x)) / sd(x))
}

clean_data$Age_MinMax <- min_max_scale(clean_data$Age)
clean_data$BMI_MinMax <- min_max_scale(clean_data$BMI)
clean_data$Systolic_BP_MinMax <- min_max_scale(clean_data$Systolic_BP)
clean_data$Cholesterol_MinMax <- min_max_scale(clean_data$Cholesterol_mgdL)

clean_data$Age_Zscore <- z_score_scale(clean_data$Age)
clean_data$BMI_Zscore <- z_score_scale(clean_data$BMI)

# Convert categorical to factors
clean_data$Gender_Factor <- factor(clean_data$Gender_Clean, levels = c("Male", "Female", "Other"))
clean_data$Smoking_Factor <- factor(clean_data$Smoking_Clean, levels = c("Never", "Former", "Current"))
clean_data$Risk_Factor <- factor(clean_data$Risk_Clean, levels = c("Low", "High"))

# Write Cleaned Dataset
write.csv(clean_data, "patient_health_data_cleaned.csv", row.names = FALSE)
cat("\nSuccessfully saved patient_health_data_cleaned.csv\n")

# ------------------------------------------------------------------------------
# STEP 6: SUMMARY STATISTICS & CORRELATION ANALYSIS
# ------------------------------------------------------------------------------
cat("\n=== STEP 6: CLEANED SUMMARY STATISTICS ===\n")
summary(clean_data[num_vars])

cat("\n--- Correlation Matrix ---\n")
cor_matrix <- cor(clean_data[c("Age", "BMI", "Systolic_BP", "Cholesterol_mgdL", "Exercise_Hours_Wk", "Glucose_Level")])
print(round(cor_matrix, 3))
