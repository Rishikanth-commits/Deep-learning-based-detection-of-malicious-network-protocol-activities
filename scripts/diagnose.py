import pandas as pd
import os

BASE_DIR = r"C:\Users\hp\Desktop\deep_learning_project"
TRAIN_PATH = os.path.join(BASE_DIR, "CSV_Files", "Training and Testing Sets", "UNSW_NB15_training-set1.csv")
PRE_DIR = os.path.join(BASE_DIR, "scripts", "preprocessed")
TRAIN_CSV = os.path.join(PRE_DIR, "train_preprocessed.csv")

print("=== 1. ORIGINAL CSV (before preprocess) ===")
orig_df = pd.read_csv(TRAIN_PATH)
print("attack_cat dtype:", orig_df['attack_cat'].dtype)
print("Unique values (first 15):", orig_df['attack_cat'].unique()[:15])
print("Value counts:\n", orig_df['attack_cat'].value_counts().head())

print("\n=== 2. PREPROCESSED CSV (after preprocess) ===")
pre_df = pd.read_csv(TRAIN_CSV)
print("attack_cat dtype:", pre_df['attack_cat'].dtype)
print("Unique values (first 15):", pre_df['attack_cat'].unique()[:15])
print("Value counts:\n", pre_df['attack_cat'].value_counts().head())

print("\n=== 3. IS PREPROCESS WORKING? ===")
if len(pre_df['attack_cat'].unique()) == 10:
    print("✅ GOOD: 10 classes preserved!")
else:
    print("❌ BAD: Only", len(pre_df['attack_cat'].unique()), "classes!")