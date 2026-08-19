import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set aesthetic styling matching ggplot2 / seaborn darkgrid / modern analytical style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

# 1. Load Raw Dataset
df_raw = pd.read_csv("patient_health_data_raw.csv")

# Capture initial missing values
raw_missing = df_raw.isnull().sum()

# 2. Perform Data Cleaning in Python matching 01_data_cleaning_and_eda.R logic
df_clean = df_raw.copy()

# Clean Gender
df_clean['Gender_Clean'] = df_clean['Gender'].astype(str).str.strip()
df_clean['Gender_Clean'] = df_clean['Gender_Clean'].replace({
    'M': 'Male', 'male': 'Male',
    'F': 'Female', 'female': 'Female',
    'nan': np.nan, 'None': np.nan
})

# Clean Smoking Status
df_clean['Smoking_Clean'] = df_clean['Smoking_Status'].astype(str).str.strip().str.capitalize()
df_clean['Smoking_Clean'] = df_clean['Smoking_Clean'].replace({
    'Never': 'Never', 'Former': 'Former', 'Current': 'Current', 'Smoker': 'Current',
    'Nan': np.nan, 'None': np.nan
})

# Clean Heart Disease Risk
df_clean['Risk_Clean'] = df_clean['Heart_Disease_Risk'].astype(str).str.strip()
df_clean['Risk_Clean'] = df_clean['Risk_Clean'].replace({
    '1': 'High', '0': 'Low', 'nan': np.nan, 'None': np.nan
})

# Mode Imputation Function
def mode_impute(series):
    mode_val = series.dropna().mode()[0]
    return series.fillna(mode_val)

df_clean['Gender_Clean'] = mode_impute(df_clean['Gender_Clean'])
df_clean['Smoking_Clean'] = mode_impute(df_clean['Smoking_Clean'])
df_clean['Risk_Clean'] = mode_impute(df_clean['Risk_Clean'])

# Fix Age invalid values (< 0)
df_clean.loc[df_clean['Age'] < 0, 'Age'] = np.nan

# Median Imputation for Numeric
num_cols = ['Age', 'BMI', 'Systolic_BP', 'Cholesterol_mgdL', 'Exercise_Hours_Wk', 'Fast_Food_Meals_Wk', 'Glucose_Level', 'Annual_Income_USD']
median_imputed_values = {}
for col in num_cols:
    med = df_clean[col].median()
    median_imputed_values[col] = med
    df_clean[col] = df_clean[col].fillna(med)

# Outlier Detection & Winsorization
winsorized_cols = ['Age', 'BMI', 'Systolic_BP', 'Cholesterol_mgdL', 'Glucose_Level']
outliers_detected = {}

def winsorize(series, low=0.01, high=0.99):
    q_low = series.quantile(low)
    q_high = series.quantile(high)
    return series.clip(lower=q_low, upper=q_high)

for col in winsorized_cols:
    q25 = df_clean[col].quantile(0.25)
    q75 = df_clean[col].quantile(0.75)
    iqr = q75 - q25
    outlier_mask = (df_clean[col] < (q25 - 1.5 * iqr)) | (df_clean[col] > (q75 + 1.5 * iqr))
    outliers_detected[col] = int(outlier_mask.sum())
    df_clean[col] = winsorize(df_clean[col])

# Normalization (Min-Max Scaling) & Standardization (Z-score)
for col in ['Age', 'BMI', 'Systolic_BP', 'Cholesterol_mgdL']:
    min_val = df_clean[col].min()
    max_val = df_clean[col].max()
    df_clean[f'{col}_MinMax'] = (df_clean[col] - min_val) / (max_val - min_val)
    
    mean_val = df_clean[col].mean()
    std_val = df_clean[col].std()
    df_clean[f'{col}_Zscore'] = (df_clean[col] - mean_val) / std_val

df_clean.to_csv("patient_health_data_cleaned.csv", index=False)
print("Saved patient_health_data_cleaned.csv")

# ==============================================================================
# GENERATE VISUAL CHARTS
# ==============================================================================

# Chart 1: Missing Data Before vs After Cleaning
fig, ax = plt.subplots(figsize=(10, 5))
missing_df = pd.DataFrame({
    'Variable': raw_missing.index,
    'Raw NA Count': raw_missing.values,
    'Cleaned NA Count': df_clean[raw_missing.index].isnull().sum().values
})
missing_df = missing_df[missing_df['Raw NA Count'] > 0].sort_values(by='Raw NA Count', ascending=False)

bar_width = 0.35
x = np.arange(len(missing_df))
ax.bar(x - bar_width/2, missing_df['Raw NA Count'], bar_width, label='Raw Dataset (Uncleaned)', color='#D9534F', alpha=0.85)
ax.bar(x + bar_width/2, missing_df['Cleaned NA Count'], bar_width, label='Cleaned Dataset (Imputed)', color='#5CB85C', alpha=0.85)

ax.set_title('Figure 1: Missing Value Counts per Variable Before & After Imputation', fontsize=14, fontweight='bold', pad=15)
ax.set_ylabel('Number of Missing (NA) Records', fontsize=12)
ax.set_xticks(x)
ax.set_xticklabels(missing_df['Variable'], rotation=30, ha='right', fontsize=10)
ax.legend(fontsize=11)
plt.tight_layout()
plt.savefig("01_missing_data_chart.png", dpi=300)
plt.close()

# Chart 2: Outlier Treatment (Boxplots Before & After Winsorization for Systolic_BP and Age)
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

sns.boxplot(y=df_raw['Systolic_BP'], ax=axes[0], color='#F0AD4E', width=0.4)
axes[0].set_title('Systolic BP (Raw - With Extreme Outliers)', fontsize=12, fontweight='bold')
axes[0].set_ylabel('mmHg', fontsize=11)

sns.boxplot(y=df_clean['Systolic_BP'], ax=axes[1], color='#0275D8', width=0.4)
axes[1].set_title('Systolic BP (Cleaned - Winsorized at 1st/99th Percentile)', fontsize=12, fontweight='bold')
axes[1].set_ylabel('mmHg', fontsize=11)

plt.suptitle('Figure 2: Impact of Winsorization on Outlier Mitigation in Systolic Blood Pressure', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig("02_outlier_boxplots.png", dpi=300)
plt.close()

# Chart 3: Univariate Distributions (Histogram + KDE for Age, BMI, Systolic_BP)
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

sns.histplot(df_clean['Age'], kde=True, ax=axes[0], color='#1B365D', bins=20)
axes[0].set_title('Age Distribution (Cleaned)', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Age (Years)', fontsize=11)

sns.histplot(df_clean['BMI'], kde=True, ax=axes[1], color='#4A90E2', bins=20)
axes[1].set_title('BMI Distribution (Cleaned)', fontsize=12, fontweight='bold')
axes[1].set_xlabel('BMI (kg/m²)', fontsize=11)

sns.histplot(df_clean['Systolic_BP_MinMax'], kde=True, ax=axes[2], color='#50E3C2', bins=20)
axes[2].set_title('Systolic BP (Min-Max Normalized)', fontsize=12, fontweight='bold')
axes[2].set_xlabel('Normalized Scale [0, 1]', fontsize=11)

plt.suptitle('Figure 3: Univariate Frequency Distributions of Clinical Measurements', fontsize=14, fontweight='bold', y=1.03)
plt.tight_layout()
plt.savefig("03_univariate_distributions.png", dpi=300)
plt.close()

# Chart 4: Bivariate Risk Analysis (Systolic BP by Heart Disease Risk and Gender)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

sns.boxplot(x='Risk_Clean', y='Systolic_BP', data=df_clean, ax=axes[0], palette=['#5CB85C', '#D9534F'])
axes[0].set_title('Systolic BP across Heart Disease Risk Levels', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Heart Disease Risk Level', fontsize=11)
axes[0].set_ylabel('Systolic BP (mmHg)', fontsize=11)

sns.scatterplot(x='Age', y='Systolic_BP', hue='Risk_Clean', style='Smoking_Clean', data=df_clean, ax=axes[1], palette=['#5CB85C', '#D9534F'], alpha=0.7)
axes[1].set_title('Age vs. Systolic BP by Risk Level & Smoking Status', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Age (Years)', fontsize=11)
axes[1].set_ylabel('Systolic BP (mmHg)', fontsize=11)

plt.suptitle('Figure 4: Bivariate Relationships between Clinical Metrics and Cardiovascular Risk', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig("04_bivariate_risk_analysis.png", dpi=300)
plt.close()

# Chart 5: Correlation Matrix Heatmap
plt.figure(figsize=(9, 7))
corr_cols = ['Age', 'BMI', 'Systolic_BP', 'Cholesterol_mgdL', 'Exercise_Hours_Wk', 'Fast_Food_Meals_Wk', 'Glucose_Level', 'Annual_Income_USD']
corr_matrix = df_clean[corr_cols].corr()

sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='Blues', linewidths=0.8, cbar_kws={'label': 'Pearson Correlation Coefficient'})
plt.title('Figure 5: Pearson Correlation Heatmap across Continuous Features', fontsize=14, fontweight='bold', pad=15)
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(rotation=0, fontsize=10)
plt.tight_layout()
plt.savefig("05_correlation_heatmap.png", dpi=300)
plt.close()

print("Successfully generated all 5 chart images!")
