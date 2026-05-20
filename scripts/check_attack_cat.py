# check_attack_cat.py
import pandas as pd
import os

BASE = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
FULL = os.path.join(BASE, "full_preprocessed.csv")

df = pd.read_csv(FULL)
print("Unique attack_cat values:")
print(df['attack_cat'].unique())
print(f"Total rows: {len(df)}")