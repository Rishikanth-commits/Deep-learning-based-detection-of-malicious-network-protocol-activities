# debug_labels.py
import pandas as pd
import joblib

meta = joblib.load(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\preprocess_meta.joblib")
le = meta['le_dict']['attack_cat']

train = pd.read_csv(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\train_final.csv")
test = pd.read_csv(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\test_final.csv")

print("LE CLASSES:", le.classes_)
print("\nTRAIN attack_cat unique:", sorted(train['attack_cat'].unique()))
print("TEST attack_cat unique:", sorted(test['attack_cat'].unique()))
print("\nTRAIN attack_cat value counts:")
print(train['attack_cat'].value_counts().sort_index())
print("\nTEST attack_cat value counts:")
print(test['attack_cat'].value_counts().sort_index())