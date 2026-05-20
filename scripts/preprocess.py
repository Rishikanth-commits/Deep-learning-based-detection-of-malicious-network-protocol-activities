# preprocess_and_split.py (RUN THIS ONCE - FULLY WORKING)

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import os

# PATHS
BASE = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets"
FULL_CSV = os.path.join(BASE, "full_original.csv")
PRE = BASE
os.makedirs(PRE, exist_ok=True)

# OUTPUT
TRAIN_OUT = os.path.join(PRE, "train_final.csv")
TEST_OUT  = os.path.join(PRE, "test_final.csv")
META_OUT  = os.path.join(PRE, "preprocess_meta.joblib")

print("Loading full data...")
df = pd.read_csv(FULL_CSV)

# Fill attack_cat
df['attack_cat'] = df['attack_cat'].fillna('Normal')

# Drop id
if 'id' in df.columns:
    df = df.drop('id', axis=1)

# Categorical columns
cat_cols = ['proto', 'service', 'state']
cat_cols = [c for c in cat_cols if c in df.columns]

# Fill missing
for col in df.select_dtypes(include=['float64', 'int64']).columns:
    df[col] = df[col].fillna(df[col].median())

for col in cat_cols:
    df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'missing')

# Label Encode ALL categorical + attack_cat on FULL data
le_dict = {}
for col in cat_cols + ['attack_cat']:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    le_dict[col] = le

# Separate features and labels
X = df.drop(['label', 'attack_cat'], axis=1)
y_label = df['label']
y_attack = df['attack_cat']

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
X_scaled = pd.DataFrame(X_scaled, columns=X.columns)

# Add back labels
df_processed = X_scaled.copy()
df_processed['label'] = y_label.values
df_processed['attack_cat'] = y_attack.values

# Stratified split on attack_cat
train_df, test_df = train_test_split(
    df_processed, test_size=0.3, stratify=df_processed['attack_cat'], random_state=42
)

# Save
train_df.to_csv(TRAIN_OUT, index=False)
test_df.to_csv(TEST_OUT, index=False)

# Save metadata
feat_cols = [c for c in X.columns]
joblib.dump({
    'scaler': scaler,
    'le_dict': le_dict,
    'feat_cols': feat_cols,
    'attack_classes': le_dict['attack_cat'].classes_
}, META_OUT)

print(f"Train: {len(train_df)} | Test: {len(test_df)}")
print(f"Features: {len(feat_cols)}")
print(f"Attack classes: {le_dict['attack_cat'].classes_}")
print(f"Saved: {TRAIN_OUT}, {TEST_OUT}, {META_OUT}")