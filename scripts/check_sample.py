# check_sample_real.py
import pandas as pd
import joblib

meta = joblib.load(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\preprocess_meta.joblib")
le = meta['le_dict']['attack_cat']

df = pd.read_csv(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\sample_test.csv")
df['attack_cat_name'] = le.inverse_transform(df['attack_cat'])

print("REAL LABELS:")
print(df[['label', 'attack_cat', 'attack_cat_name']])