# scripts/print_features.py
import joblib
import os

PRE_DIR = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
features = joblib.load(os.path.join(PRE_DIR, "feature_columns.pkl"))
print("Your model expects these 20 features:")
for i, f in enumerate(features, 1):
    print(f"{i:2d}. {f}")