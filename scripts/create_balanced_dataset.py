# create_balanced_dataset.py
import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split

PRE = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
train_df = pd.read_csv(os.path.join(PRE, "train_preprocessed.csv"))
le_attack = joblib.load(os.path.join(PRE, "label_encoders.pkl"))['attack_cat']
feat_cols = joblib.load(os.path.join(PRE, "feature_columns.pkl"))

SAMPLES_PER_CLASS = 1000
balanced = []

for cls in le_attack.classes_:
    cls_idx = le_attack.transform([cls])[0]
    cls_df = train_df[train_df['attack_cat'] == cls_idx]
    if len(cls_df) > SAMPLES_PER_CLASS:
        cls_df = cls_df.sample(SAMPLES_PER_CLASS, random_state=42)
    balanced.append(cls_df)

balanced_df = pd.concat(balanced, ignore_index=True)
balanced_df = balanced_df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
out_path = os.path.join(PRE, "train_balanced.csv")
balanced_df.to_csv(out_path, index=False)
print(f"Balanced dataset saved: {len(balanced_df)} samples")