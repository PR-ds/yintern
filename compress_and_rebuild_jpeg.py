import os
from PIL import Image
import docx

images_to_convert = [
    ("fig1_sysbp_distribution.png", "fig1_sysbp_distribution.jpg"),
    ("fig2_faceted_bmi_boxplot.png", "fig2_faceted_bmi_boxplot.jpg"),
    ("fig3_age_vs_sysbp_scatter.png", "fig3_age_vs_sysbp_scatter.jpg"),
    ("fig4_proportional_risk_bar.png", "fig4_proportional_risk_bar.jpg"),
    ("fig5_time_series_trend.png", "fig5_time_series_trend.jpg"),
    ("fig6_income_exercise_violin.png", "fig6_income_exercise_violin.jpg"),
    ("fig7_correlation_tilemap.png", "fig7_correlation_tilemap.jpg"),
    ("fig8_executive_dashboard.png", "fig8_executive_dashboard.jpg"),
    ("01_missing_data_chart.png", "01_missing_data_chart.jpg"),
    ("02_outlier_boxplots.png", "02_outlier_boxplots.jpg"),
    ("03_univariate_distributions.png", "03_univariate_distributions.jpg"),
    ("04_bivariate_risk_analysis.png", "04_bivariate_risk_analysis.jpg"),
    ("05_correlation_heatmap.png", "05_correlation_heatmap.jpg")
]

print("Converting and compressing images to high-quality JPG (quality=85)...")
for png_name, jpg_name in images_to_convert:
    if os.path.exists(png_name):
        with Image.open(png_name) as img:
            rgb_img = img.convert("RGB")
            # Resize slightly to max width 1400px
            w, h = rgb_img.size
            if w > 1400:
                new_w = 1400
                new_h = int(h * (1400.0 / w))
                rgb_img = rgb_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            rgb_img.save(jpg_name, "JPEG", quality=85, optimize=True)
            jpg_size = os.path.getsize(jpg_name) / 1024.0
            print(f"Saved {jpg_name}: {jpg_size:.1f} KB")

# Update build_visualization_report.py to use .jpg filenames
with open("build_visualization_report.py", "r") as f:
    code_vis = f.read()

for png_name, jpg_name in images_to_convert:
    code_vis = code_vis.replace(png_name, jpg_name)

with open("build_visualization_report.py", "w") as f:
    f.write(code_vis)

# Update build_word_document.py to use .jpg filenames
with open("build_word_document.py", "r") as f:
    code_doc = f.read()

for png_name, jpg_name in images_to_convert:
    code_doc = code_doc.replace(png_name, jpg_name)

with open("build_word_document.py", "w") as f:
    f.write(code_doc)

print("\nRebuilding Advanced_Data_Visualization_Report_R.docx...")
os.system("python build_visualization_report.py")

print("\nRebuilding Comprehensive_Data_Cleaning_and_EDA_Report.docx...")
os.system("python build_word_document.py")

doc1 = "Advanced_Data_Visualization_Report_R.docx"
doc2 = "Comprehensive_Data_Cleaning_and_EDA_Report.docx"

if os.path.exists(doc1):
    size1_kb = os.path.getsize(doc1) / 1024.0
    print(f"\n{doc1} size: {size1_kb:.2f} KB ({size1_kb/1024.0:.2f} MB)")
if os.path.exists(doc2):
    size2_kb = os.path.getsize(doc2) / 1024.0
    print(f"{doc2} size: {size2_kb:.2f} KB ({size2_kb/1024.0:.2f} MB)")
