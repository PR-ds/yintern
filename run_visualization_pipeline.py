import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.dates as mdates
import os

# Set global aesthetic styling matching ggplot2 / seaborn whitegrid
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

# 1. Load Cleaned Dataset
df_clean = pd.read_csv("patient_health_data_cleaned.csv")
df_clean['Reg_Date'] = pd.to_datetime(df_clean['Registration_Date'], errors='coerce')
df_clean['YearMonth'] = df_clean['Reg_Date'].dt.to_period('M')

# Categorical Exercise Tiers
df_clean['Exercise_Tier'] = pd.cut(
    df_clean['Exercise_Hours_Wk'],
    bins=[-1, 1.5, 4.0, 20],
    labels=['Low (<1.5 hrs)', 'Moderate (1.5-4 hrs)', 'High (>4 hrs)']
)

print(f"Loaded clean dataset: N = {len(df_clean)} rows.")

# ==============================================================================
# FIGURE 1: Annotated Histogram & Density Plot (Systolic BP)
# ==============================================================================
fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(df_clean['Systolic_BP'], kde=True, ax=ax, color='#1B365D', bins=22, stat='density', alpha=0.55)

# Add clinical threshold lines
ax.axvline(120, color='#F0AD4E', linestyle='--', linewidth=2, label='Normal Threshold (120 mmHg)')
ax.axvline(140, color='#D9534F', linestyle='--', linewidth=2, label='Hypertension Stage-1 (140 mmHg)')

ax.set_title('Figure 1: Distribution of Systolic Blood Pressure with Clinical Risk Thresholds', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Systolic Blood Pressure (mmHg)', fontsize=11)
ax.set_ylabel('Probability Density', fontsize=11)
ax.legend(fontsize=10, loc='upper right')

# Annotations
ax.annotate('Elevated Risk Zone', xy=(145, 0.015), xytext=(160, 0.020),
            arrowprops=dict(facecolor='#D9534F', shrink=0.05, width=1.5, headwidth=8),
            fontsize=10, fontweight='bold', color='#D9534F')

plt.tight_layout()
plt.savefig("fig1_sysbp_distribution.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 2: Faceted Grouped Boxplot (BMI by Smoking Status & Gender)
# ==============================================================================
g = sns.catplot(
    data=df_clean, x='Smoking_Clean', y='BMI', col='Gender_Clean',
    kind='box', palette=['#1B365D', '#4A90E2', '#50E3C2'], height=4.5, aspect=0.9, width=0.45
)
g.fig.subplots_adjust(top=0.82)
g.fig.suptitle('Figure 2: Body Mass Index (BMI) across Smoking Status Faceted by Gender', fontsize=13, fontweight='bold')
g.set_axis_labels('Smoking Status Category', 'Body Mass Index (kg/m²)')
g.set_titles(col_template='Gender: {col_name}', size=11)

plt.savefig("fig2_faceted_bmi_boxplot.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 3: Multivariate Scatter Plot with Linear Regression Trend Lines
# ==============================================================================
fig, ax = plt.subplots(figsize=(9, 5.5))
palette_risk = {'Low': '#5CB85C', 'High': '#D9534F'}

sns.scatterplot(
    data=df_clean, x='Age', y='Systolic_BP', hue='Risk_Clean', style='Risk_Clean',
    palette=palette_risk, alpha=0.75, s=60, ax=ax
)

# Linear regression trends for Low vs High risk
sns.regplot(data=df_clean[df_clean['Risk_Clean']=='Low'], x='Age', y='Systolic_BP', scatter=False, ax=ax, color='#5CB85C', label='Low Risk Trend (lm)')
sns.regplot(data=df_clean[df_clean['Risk_Clean']=='High'], x='Age', y='Systolic_BP', scatter=False, ax=ax, color='#D9534F', label='High Risk Trend (lm)')

ax.set_title('Figure 3: Age vs. Systolic Blood Pressure by Cardiovascular Risk Level', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Patient Age (Years)', fontsize=11)
ax.set_ylabel('Systolic Blood Pressure (mmHg)', fontsize=11)
ax.legend(title='Cardiovascular Risk', fontsize=10, title_fontsize=11)

plt.tight_layout()
plt.savefig("fig3_age_vs_sysbp_scatter.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 4: Stacked 100% Proportional Bar Chart
# ==============================================================================
cross_tab = pd.crosstab(df_clean['Smoking_Clean'], df_clean['Risk_Clean'], normalize='index') * 100

fig, ax = plt.subplots(figsize=(8.5, 5))
cross_tab.plot(kind='bar', stacked=True, color=['#5CB85C', '#D9534F'], ax=ax, width=0.5, alpha=0.9)

ax.set_title('Figure 4: Proportion of Heart Disease Risk Levels across Smoking Status', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Smoking Status Category', fontsize=11)
ax.set_ylabel('Percentage of Patients (%)', fontsize=11)
ax.set_xticklabels(cross_tab.index, rotation=0, fontsize=10)
ax.legend(title='Heart Disease Risk', fontsize=10, loc='upper right')

# Add percentage annotations on bars
for c in ax.containers:
    for rect in c:
        height = rect.get_height()
        if height > 5:
            ax.annotate(f'{height:.1f}%',
                        xy=(rect.get_x() + rect.get_width() / 2, rect.get_y() + height / 2),
                        ha='center', va='center', color='white', fontweight='bold', fontsize=10)

plt.tight_layout()
plt.savefig("fig4_proportional_risk_bar.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 5: Time Series Telemetry Trend Line Chart
# ==============================================================================
monthly_df = df_clean.groupby('YearMonth')[['Cholesterol_mgdL', 'Glucose_Level']].mean().reset_index()
monthly_df['DateStr'] = monthly_df['YearMonth'].dt.to_timestamp()

fig, ax1 = plt.subplots(figsize=(10, 5))

color1 = '#1B365D'
ax1.plot(monthly_df['DateStr'], monthly_df['Cholesterol_mgdL'], color=color1, marker='o', linewidth=2.5, label='Mean Cholesterol (mg/dL)')
ax1.set_xlabel('Registration Period (Month-Year)', fontsize=11)
ax1.set_ylabel('Mean Cholesterol (mg/dL)', color=color1, fontsize=11)
ax1.tick_params(axis='y', labelcolor=color1)
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))

ax2 = ax1.twinx()
color2 = '#E67E22'
ax2.plot(monthly_df['DateStr'], monthly_df['Glucose_Level'], color=color2, marker='s', linestyle='--', linewidth=2, label='Mean Glucose (mg/dL)')
ax2.set_ylabel('Mean Glucose Level (mg/dL)', color=color2, fontsize=11)
ax2.tick_params(axis='y', labelcolor=color2)

plt.title('Figure 5: Monthly Clinical Telemetry Trends (Cholesterol & Fasting Glucose: 2021–2023)', fontsize=13, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig("fig5_time_series_trend.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 6: Hybrid Violin Plot with Embedded Inner Boxplot
# ==============================================================================
fig, ax = plt.subplots(figsize=(9, 5))

sns.violinplot(data=df_clean, x='Exercise_Tier', y='Annual_Income_USD', palette='Blues', inner=None, ax=ax, alpha=0.6)
sns.boxplot(data=df_clean, x='Exercise_Tier', y='Annual_Income_USD', width=0.15, palette='Blues', ax=ax, boxprops=dict(facecolor='white', alpha=0.8))

ax.set_title('Figure 6: Annual Household Income Distribution across Physical Exercise Tiers', fontsize=13, fontweight='bold', pad=15)
ax.set_xlabel('Weekly Exercise Intensity Tier', fontsize=11)
ax.set_ylabel('Annual Income (USD $)', fontsize=11)
ax.yaxis.set_major_formatter('${x:,.0f}')

plt.tight_layout()
plt.savefig("fig6_income_exercise_violin.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 7: Annotated Pearson Correlation Heatmap Matrix
# ==============================================================================
fig, ax = plt.subplots(figsize=(8.5, 6.5))
corr_cols = ['Age', 'BMI', 'Systolic_BP', 'Cholesterol_mgdL', 'Exercise_Hours_Wk', 'Fast_Food_Meals_Wk', 'Glucose_Level', 'Annual_Income_USD']
corr_mat = df_clean[corr_cols].corr()

sns.heatmap(corr_mat, annot=True, fmt='.2f', cmap='Blues', linewidths=1.0, cbar_kws={'label': 'Pearson Correlation Coefficient (r)'}, ax=ax)

ax.set_title('Figure 7: Pairwise Pearson Correlation Matrix Heatmap', fontsize=13, fontweight='bold', pad=15)
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(rotation=0, fontsize=10)

plt.tight_layout()
plt.savefig("fig7_correlation_tilemap.png", dpi=300)
plt.close()

# ==============================================================================
# FIGURE 8: 4-Panel Integrated Executive Clinical Dashboard
# ==============================================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Panel 1: Systolic BP Histogram
sns.histplot(df_clean['Systolic_BP'], kde=True, ax=axes[0, 0], color='#1B365D', bins=18)
axes[0, 0].set_title('Panel A: Systolic Blood Pressure Distribution', fontsize=11, fontweight='bold')
axes[0, 0].set_xlabel('Systolic BP (mmHg)', fontsize=10)

# Panel 2: Risk by Smoking Proportional Bar
cross_tab.plot(kind='bar', stacked=True, color=['#5CB85C', '#D9534F'], ax=axes[0, 1], width=0.5, legend=False)
axes[0, 1].set_title('Panel B: Heart Disease Risk by Smoking Status', fontsize=11, fontweight='bold')
axes[0, 1].set_xlabel('Smoking Status', fontsize=10)
axes[0, 1].set_ylabel('Proportion (%)', fontsize=10)
axes[0, 1].set_xticklabels(cross_tab.index, rotation=0, fontsize=9)

# Panel 3: Age vs BP Scatter
sns.scatterplot(data=df_clean, x='Age', y='Systolic_BP', hue='Risk_Clean', palette=palette_risk, alpha=0.7, ax=axes[1, 0])
axes[1, 0].set_title('Panel C: Age vs. Systolic BP by Risk Group', fontsize=11, fontweight='bold')
axes[1, 0].set_xlabel('Age (Years)', fontsize=10)
axes[1, 0].set_ylabel('Systolic BP (mmHg)', fontsize=10)

# Panel 4: Income by Exercise Tier Boxplot
sns.boxplot(data=df_clean, x='Exercise_Tier', y='Annual_Income_USD', palette='Blues', ax=axes[1, 1], width=0.4)
axes[1, 1].set_title('Panel D: Income across Exercise Tiers', fontsize=11, fontweight='bold')
axes[1, 1].set_xlabel('Exercise Tier', fontsize=10)
axes[1, 1].set_ylabel('Income ($)', fontsize=10)

plt.suptitle('Figure 8: Integrated 4-Panel Executive Clinical Telemetry Dashboard', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("fig8_executive_dashboard.png", dpi=300)
plt.close()

print("Successfully generated all 8 visualization figures!")
