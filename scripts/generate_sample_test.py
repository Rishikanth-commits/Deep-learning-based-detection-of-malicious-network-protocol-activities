# generate_sample_tests.py (FINAL - STRING LABELS!)
import pandas as pd
import joblib
import numpy as np
import os

BASE = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets"
META_FILE = os.path.join(BASE, "preprocess_meta.joblib")
TEST_CSV = os.path.join(BASE, "sample_test2.csv")
OUT_DIR = os.path.join(BASE, "sample_tests")
os.makedirs(OUT_DIR, exist_ok=True)

meta = joblib.load(META_FILE)
le_attack = meta['le_dict']['attack_cat']
classes = le_attack.classes_

df_test = pd.read_csv(TEST_CSV)

# DECODE attack_cat to original string
df_test['attack_cat_str'] = le_attack.inverse_transform(df_test['attack_cat'])

np.random.seed(42)
for i in range(1, 11):
    sampled = []
    for cat_idx in df_test['attack_cat'].unique():
        subset = df_test[df_test['attack_cat'] == cat_idx]
        if len(subset) > 0:
            n = min(15, len(subset))
            sampled.append(subset.sample(n, random_state=i * 10 + cat_idx))

    sample = pd.concat(sampled, ignore_index=True)
    
    if len(sample) < 100:
        extra = df_test.drop(sample.index).sample(100 - len(sample), random_state=i)
        sample = pd.concat([sample, extra])
    
    sample = sample.sample(100, random_state=i).reset_index(drop=True)
    
    # REPLACE encoded attack_cat with STRING
    final_sample = sample.copy()
    final_sample['attack_cat'] = final_sample['attack_cat_str']
    final_sample = final_sample.drop('attack_cat_str', axis=1)

    out_path = os.path.join(OUT_DIR, f"sample_test_{i}.csv")
    final_sample.to_csv(out_path, index=False)
    print(f"Saved: {out_path} | Rows: 100 | Classes: {final_sample['attack_cat'].nunique()}")