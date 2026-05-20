# split_data.py (USE ORIGINAL DATA)
import pandas as pd
from sklearn.model_selection import train_test_split
import os

BASE = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets"
FULL = os.path.join(BASE, "full_original.csv")

df = pd.read_csv(FULL)

# Fill NaN in attack_cat
df['attack_cat'] = df['attack_cat'].fillna('Normal')

# Stratified split
train_df, test_df = train_test_split(df, test_size=0.3, stratify=df['attack_cat'], random_state=42)

train_df.to_csv(os.path.join(BASE, "train_preprocessed.csv"), index=False)
test_df.to_csv(os.path.join(BASE, "test_preprocessed.csv"), index=False)

# Stats
train_normal = (train_df['label'] == 0).sum()
test_normal  = (test_df['label'] == 0).sum()

print(f"Train: {len(train_df)} | Test: {len(test_df)}")
print(f"Train Normal: {train_normal} | Attack: {len(train_df)-train_normal} | %: {(len(train_df)-train_normal)/len(train_df)*100:.1f}%")
print(f"Test  Normal: {test_normal}  | Attack: {len(test_df)-test_normal}  | %: {(len(test_df)-test_normal)/len(test_df)*100:.1f}%")