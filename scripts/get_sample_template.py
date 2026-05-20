# scripts/get_sample_template.py
import joblib
import pandas as pd
import os

PRE_DIR = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
features = joblib.load(os.path.join(PRE_DIR, "feature_columns.pkl"))

print("Your model expects these 20 features:")
for i, f in enumerate(features, 1):
    print(f"{i:2d}. {f}")

# Create empty template with correct columns
df_template = pd.DataFrame(columns=features)
df_template.to_csv("sample_input_template.csv", index=False)
print("\nTemplate saved: sample_input_template.csv")
print("Fill this file with real data and rename to sample_input.csv")