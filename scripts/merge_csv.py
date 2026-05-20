# merge_original.py
import pandas as pd
import os

BASE = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets"

train = pd.read_csv(os.path.join(BASE, "UNSW_NB15_training-set.csv"))
test  = pd.read_csv(os.path.join(BASE, "UNSW_NB15_testing-set.csv"))

full = pd.concat([train, test], ignore_index=True)
full.to_csv(os.path.join(BASE, "full_original.csv"), index=False)

print(f"Total: {len(full)}")
print(full['attack_cat'].value_counts())
print(full['label'].value_counts())