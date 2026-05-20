import joblib
import pandas as pd
import os

BASE_DIR = r"C:\Users\hp\Desktop\deep_learning_project"
PRE_DIR = os.path.join(BASE_DIR, "scripts", "preprocessed")

# Load preprocessors
scaler = joblib.load(os.path.join(PRE_DIR, "scaler.pkl"))
selected_features = joblib.load(os.path.join(PRE_DIR, "feature_columns.pkl"))

# Load your sample CSV
df = pd.read_csv(r"C:\Users\hp\Desktop\deep_learning_project\sample_input.csv")

print("🔥 CSV Columns:", len(df.columns))
print(df.columns.tolist())
print("\n🧠 Expected Columns:", len(selected_features))
print(selected_features)
print("\n⚠️ Missing Columns:", [c for c in selected_features if c not in df.columns])
print("\n🚫 Extra Columns:", [c for c in df.columns if c not in selected_features])
