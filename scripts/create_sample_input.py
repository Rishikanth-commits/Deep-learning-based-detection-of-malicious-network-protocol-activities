# scripts/create_sample_input.py
import joblib
import pandas as pd
import os

PRE_DIR = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
features = joblib.load(os.path.join(PRE_DIR, "feature_columns.pkl"))

print("Your model expects these 20 features:")
for i, f in enumerate(features, 1):
    print(f"{i:2d}. {f}")

# Create sample data
data = []
for i in range(10):
    row = {}
    for col in features:
        if col in ["proto", "service"]:
            row[col] = "tcp" if i % 2 == 0 else "udp"
        elif col == "attack_cat":
            attacks = ["Normal", "DoS", "Exploits", "Reconnaissance", "Fuzzers"]
            row[col] = attacks[i % 5]
        else:
            row[col] = round(1000 * (i + 1) * (1 if "sbytes" in col else 0.5), 2)
    data.append(row)

df = pd.DataFrame(data)
df = df[features + (["attack_cat"] if "attack_cat" in df.columns else [])]
path = r"C:\Users\hp\Desktop\deep_learning_project\sample_input.csv"
df.to_csv(path, index=False)
print(f"\nCORRECT sample_input.csv saved to:\n{path}")