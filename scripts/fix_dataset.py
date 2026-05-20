# fix_dataset.py
import pandas as pd, os
from sklearn.utils import shuffle

BASE = r"C:\Users\hp\Desktop\deep_learning_project"
ORIG = os.path.join(BASE, "CSV_Files", "Training and Testing Sets", "UNSW_NB15_training-set.csv")
OUT  = os.path.join(BASE, "CSV_Files", "Training and Testing Sets", "UNSW_NB15_training-set2.csv")

NORMAL_KEEP = 20_000          # you can raise to 30 k if you have RAM

print("Loading original...")
df = pd.read_csv(ORIG)
df['attack_cat'] = df['attack_cat'].astype(str)

norm = df[df['attack_cat'] == 'Normal']
atk  = df[df['attack_cat'] != 'Normal']

norm = norm.sample(n=NORMAL_KEEP, random_state=42)
balanced = pd.concat([norm, atk], ignore_index=True)

balanced = shuffle(balanced, random_state=42).reset_index(drop=True)
balanced.to_csv(OUT, index=False)

print(f"Saved {balanced.shape[0]} rows → {OUT}")
print(balanced['attack_cat'].value_counts().sort_index())
print("Unique classes:", balanced['attack_cat'].nunique())