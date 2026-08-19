import os
from PIL import Image
import docx

# List of image files to compress
images_to_compress = [
    "fig1_sysbp_distribution.png",
    "fig2_faceted_bmi_boxplot.png",
    "fig3_age_vs_sysbp_scatter.png",
    "fig4_proportional_risk_bar.png",
    "fig5_time_series_trend.png",
    "fig6_income_exercise_violin.png",
    "fig7_correlation_tilemap.png",
    "fig8_executive_dashboard.png",
    "01_missing_data_chart.png",
    "02_outlier_boxplots.png",
    "03_univariate_distributions.png",
    "04_bivariate_risk_analysis.png",
    "05_correlation_heatmap.png"
]

print("Compressing image figures...")
for img_name in images_to_compress:
    if os.path.exists(img_name):
        orig_size = os.path.getsize(img_name) / 1024.0
        with Image.open(img_name) as img:
            # Convert RGBA to RGB if saving as JPEG or compressed PNG
            img_converted = img.convert("RGB")
            # Resize slightly if dimensions are extremely large
            w, h = img_converted.size
            if w > 1600:
                new_w = 1600
                new_h = int(h * (1600.0 / w))
                img_converted = img_converted.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # Save compressed PNG
            img_converted.save(img_name, "PNG", optimize=True)
        new_size = os.path.getsize(img_name) / 1024.0
        print(f"Compressed {img_name}: {orig_size:.1f} KB -> {new_size:.1f} KB")

# Now re-run build scripts
import subprocess
print("\nRebuilding Advanced_Data_Visualization_Report_R.docx...")
os.system("python build_visualization_report.py")

print("\nRebuilding Comprehensive_Data_Cleaning_and_EDA_Report.docx...")
os.system("python build_word_document.py")

# Check resulting file sizes
doc1 = "Advanced_Data_Visualization_Report_R.docx"
doc2 = "Comprehensive_Data_Cleaning_and_EDA_Report.docx"

if os.path.exists(doc1):
    size1_kb = os.path.getsize(doc1) / 1024.0
    print(f"\n{doc1} size: {size1_kb:.2f} KB")
if os.path.exists(doc2):
    size2_kb = os.path.getsize(doc2) / 1024.0
    print(f"{doc2} size: {size2_kb:.2f} KB")
