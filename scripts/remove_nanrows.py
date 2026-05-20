import pandas as pd
import os

# ======= CONFIG =======
BASE_DIR = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files"
INPUT_PATH = os.path.join(BASE_DIR, "merged_preprocessed.csv")  # your merged file name
OUTPUT_PATH = os.path.join(BASE_DIR, "attacks_only_cleaned.csv")

# ======= STEP 1: Load the CSV =======
df = pd.read_csv(INPUT_PATH)
print(f"[INFO] Original shape: {df.shape}")

# ======= STEP 2: Identify text columns (potentially where attack names appear) =======
text_cols = df.select_dtypes(include=['object']).columns.tolist()
print(f"[INFO] Text columns detected: {text_cols}")

# ======= STEP 3: Remove rows fully blank or all NaN =======
df.dropna(how='all', inplace=True)

# ======= STEP 4: Remove rows where all text columns are NaN or empty =======
if len(text_cols) > 0:
    df = df.dropna(subset=text_cols, how='all')
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
    df = df[(df[text_cols] != 'nan').any(axis=1)]
    df = df[(df[text_cols] != '').any(axis=1)]

# ======= STEP 5: Keep only rows that actually contain known attack names =======
attack_keywords = ['Exploits', 'DoS', 'Reconnaissance', 'Generic', 'Fuzzers',
                   'Backdoor', 'Shellcode', 'Worms', 'Analysis', 'Normal']

def has_attack(row):
    row_text = ' '.join(str(x) for x in row[text_cols]).lower()
    return any(keyword.lower() in row_text for keyword in attack_keywords)

df_attack = df[df.apply(has_attack, axis=1)]
print(f"[INFO] Cleaned data shape (attacks only): {df_attack.shape}")

# ======= STEP 6: Save the cleaned file =======
df_attack.to_csv(OUTPUT_PATH, index=False)
print(f"[SUCCESS] Cleaned attack rows saved to:\n{OUTPUT_PATH}")
