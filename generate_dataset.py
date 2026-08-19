import numpy as np
import pandas as pd
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

n = 1200

patient_ids = [f"PAT-{1000 + i}" for i in range(n)]

# Age: normally around 52, std 15, range 18 to 85. Insert NAs, negative values, and extreme high values
age = np.random.normal(52, 14, n)
age = np.clip(age, 18, 85)

# Insert NAs into Age (~6%)
na_indices_age = np.random.choice(n, size=72, replace=False)
age[na_indices_age] = np.nan

# Insert invalid/outliers into Age
outlier_idx_age_high = np.random.choice([i for i in range(n) if i not in na_indices_age], size=8, replace=False)
for idx in outlier_idx_age_high:
    age[idx] = random.choice([142.0, 150.0, 165.0])

outlier_idx_age_neg = np.random.choice([i for i in range(n) if i not in na_indices_age and i not in outlier_idx_age_high], size=5, replace=False)
for idx in outlier_idx_age_neg:
    age[idx] = random.choice([-5.0, -12.0, -2.0])

# Gender: Dirty string values
gender_choices = ["Male", "M", "male", "Female", "F", "female", "Other"]
gender_probs = [0.25, 0.15, 0.08, 0.26, 0.14, 0.08, 0.04]
genders = np.random.choice(gender_choices, size=n, p=gender_probs).astype(object)
na_indices_gender = np.random.choice(n, size=55, replace=False)
genders[na_indices_gender] = np.nan

# BMI: mean 28.2, sd 5.8
bmi = np.random.normal(28.2, 5.8, n)
bmi = np.round(bmi, 1)
na_indices_bmi = np.random.choice(n, size=80, replace=False)
bmi[na_indices_bmi] = np.nan
outlier_idx_bmi = np.random.choice([i for i in range(n) if i not in na_indices_bmi], size=10, replace=False)
for idx in outlier_idx_bmi:
    bmi[idx] = random.choice([68.5, 72.4, 78.1, 84.0])

# Systolic BP: mean 126, sd 16
systolic_bp = np.random.normal(126, 16, n)
systolic_bp = np.round(systolic_bp, 0)
na_indices_sys = np.random.choice(n, size=65, replace=False)
systolic_bp[na_indices_sys] = np.nan
outlier_idx_sys = np.random.choice([i for i in range(n) if i not in na_indices_sys], size=12, replace=False)
for idx in outlier_idx_sys:
    systolic_bp[idx] = random.choice([245.0, 255.0, 270.0])

# Cholesterol: mean 212, sd 38
cholesterol = np.random.normal(212, 38, n)
cholesterol = np.round(cholesterol, 0)
na_indices_chol = np.random.choice(n, size=88, replace=False)
cholesterol[na_indices_chol] = np.nan

# Smoking Status: dirty string categories
smoking_choices = ["Never", "NEVER", "Former", "former", "Current", "smoker"]
smoking_probs = [0.35, 0.10, 0.25, 0.05, 0.18, 0.07]
smoking = np.random.choice(smoking_choices, size=n, p=smoking_probs).astype(object)
na_indices_smoke = np.random.choice(n, size=60, replace=False)
smoking[na_indices_smoke] = np.nan

# Exercise Hours Per Week: mean 3.5, sd 2.2
exercise = np.random.exponential(scale=3.2, size=n)
exercise = np.round(exercise, 1)
na_indices_ex = np.random.choice(n, size=45, replace=False)
exercise[na_indices_ex] = np.nan

# Fast Food Meals per Week
fast_food = np.random.poisson(lam=2.8, size=n).astype(float)
na_indices_ff = np.random.choice(n, size=35, replace=False)
fast_food[na_indices_ff] = np.nan

# Glucose Level: mean 104, sd 26
glucose = np.random.normal(104, 26, n)
glucose = np.round(glucose, 1)
na_indices_glu = np.random.choice(n, size=82, replace=False)
glucose[na_indices_glu] = np.nan

# Heart Disease Risk: target variable dirty ("Low", "High", "0", "1")
risk_choices = ["Low", "High", "0", "1"]
risk_probs = [0.45, 0.35, 0.12, 0.08]
heart_risk = np.random.choice(risk_choices, size=n, p=risk_probs).astype(object)
na_indices_risk = np.random.choice(n, size=50, replace=False)
heart_risk[na_indices_risk] = np.nan

# Registration Date: mixed date formats
dates = []
for i in range(n):
    y = random.choice([2021, 2022, 2023])
    m = random.randint(1, 12)
    d = random.randint(1, 28)
    fmt_type = random.choice([1, 2, 3, 4])
    if fmt_type == 1:
        dates.append(f"{y:04d}-{m:02d}-{d:02d}")
    elif fmt_type == 2:
        dates.append(f"{m:02d}/{d:02d}/{y:04d}")
    elif fmt_type == 3:
        dates.append(f"{d:02d}-{m:02d}-{y:04d}")
    else:
        dates.append(f"{y:04d}/{m:02d}/{d:02d}")

# Annual Income USD: right skewed
income = np.random.lognormal(mean=10.9, sigma=0.6, size=n)
income = np.round(income, 2)
na_indices_inc = np.random.choice(n, size=60, replace=False)
income[na_indices_inc] = np.nan

df_raw = pd.DataFrame({
    'Patient_ID': patient_ids,
    'Age': age,
    'Gender': genders,
    'BMI': bmi,
    'Systolic_BP': systolic_bp,
    'Cholesterol_mgdL': cholesterol,
    'Smoking_Status': smoking,
    'Exercise_Hours_Wk': exercise,
    'Fast_Food_Meals_Wk': fast_food,
    'Glucose_Level': glucose,
    'Heart_Disease_Risk': heart_risk,
    'Registration_Date': dates,
    'Annual_Income_USD': income
})

df_raw.to_csv("patient_health_data_raw.csv", index=False)
print(f"Successfully generated patient_health_data_raw.csv with shape {df_raw.shape}")
