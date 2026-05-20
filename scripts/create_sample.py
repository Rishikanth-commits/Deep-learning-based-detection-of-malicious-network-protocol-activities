# create_sample.py
import pandas as pd

# Load test
df = pd.read_csv(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\test_final.csv")
sample = df.sample(10, random_state=42).reset_index(drop=True)
sample.to_csv(r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\sample_test.csv", index=False)
print("Sample saved!")