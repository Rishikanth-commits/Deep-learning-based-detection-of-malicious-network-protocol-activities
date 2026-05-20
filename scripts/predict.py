# predict.py (FINAL - WITH ACCURACY + CONFUSION MATRIX + SAMPLE TEST READY)

import torch
import torch.nn as nn
import pandas as pd
import joblib
import numpy as np
import os
from sklearn.metrics import confusion_matrix, classification_report
import seaborn as sns
import matplotlib.pyplot as plt

# ============================= PATHS =============================
MODEL_PATH = r"C:\Users\hp\Desktop\deep_learning_project\scripts\models\best_model.pth"
META_PATH  = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\preprocess_meta.joblib"
INPUT_CSV  = r"C:\Users\hp\Desktop\deep_learning_project\CSV_Files\Training and Testing Sets\sample_test.csv"  # CHANGE TO sample_test.csv IF NEEDED

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {DEVICE}")

# ============================= LOAD METADATA =============================
print("Loading metadata...")
meta = joblib.load(META_PATH)
feat_cols = meta['feat_cols']
le_attack = meta['le_dict']['attack_cat']
classes = meta['attack_classes']
n_classes = len(classes)

print(f"Features: {len(feat_cols)} | Classes: {n_classes}")

# ============================= RESBLOCK & MODEL (EXACT SAME AS TRAIN) =============================
class ResBlock(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(dim, dim), nn.BatchNorm1d(dim), nn.GELU(),
            nn.Dropout(0.3), nn.Linear(dim, dim)
        )
    def forward(self, x):
        return x + self.net(x)

class MultiHeadDNN(nn.Module):
    def __init__(self, inp_dim, n_classes):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(inp_dim, 768), nn.GELU(), nn.Dropout(0.5),
            ResBlock(768), ResBlock(768),
            nn.Linear(768, 384), nn.GELU(),
            nn.Linear(384, 256), nn.GELU()
        )
        self.bin_head = nn.Linear(256, 1)
        self.mul_head = nn.Linear(256, n_classes)

    def forward(self, x):
        z = self.shared(x)
        return self.bin_head(z).squeeze(1), self.mul_head(z)

# ============================= LOAD MODEL =============================
model = MultiHeadDNN(len(feat_cols), n_classes).to(DEVICE)
state_dict = torch.load(MODEL_PATH, map_location=DEVICE)
model.load_state_dict(state_dict)
model.eval()
print(f"Model loaded: {MODEL_PATH}")

# ============================= LOAD DATA =============================
print(f"Loading data: {INPUT_CSV}")
df = pd.read_csv(INPUT_CSV)

if not all(col in df.columns for col in feat_cols):
    raise ValueError("Input CSV missing required feature columns!")

X = df[feat_cols].values.astype(np.float32)
X_tensor = torch.tensor(X).to(DEVICE)

# ============================= PREDICT =============================
print("Predicting...")
with torch.no_grad():
    logits_bin, logits_mul = model(X_tensor)
    prob_attack = torch.sigmoid(logits_bin).cpu().numpy()
    pred_attack = (prob_attack > 0.5).astype(int)
    pred_class_idx = logits_mul.argmax(1).cpu().numpy()
    pred_class = le_attack.inverse_transform(pred_class_idx)

# ============================= RESULTS =============================
results = pd.DataFrame({
    'Probability_Attack': prob_attack.flatten(),
    'Predicted_Attack': pred_attack.flatten(),
    'Predicted_Attack_Type': pred_class
}, index=df.index)

# ============================= ACCURACY CHECK (IF LABELS PRESENT) =============================
print("\n" + "="*70)
if 'label' in df.columns:
    true_bin = df['label'].values.astype(int)
    acc_bin = (pred_attack == true_bin).mean()
    print(f"BINARY ACCURACY: {acc_bin*100:.2f}%")

if 'attack_cat' in df.columns:
    # Convert true attack_cat to encoded form
    true_cat_str = df['attack_cat'].astype(str)
    true_cat_str = true_cat_str.map(lambda x: x if x in le_attack.classes_ else 'Normal')
    true_cat_encoded = le_attack.transform(true_cat_str)
    acc_mul = (pred_class_idx == true_cat_encoded).mean()
    print(f"MULTI-CLASS ACCURACY: {acc_mul*100:.2f}%")

    # ============================= CONFUSION MATRIX =============================
    print("\nGenerating Confusion Matrix...")
    unique_labels = np.unique(np.concatenate([true_cat_encoded, pred_class_idx]))
    unique_names = [classes[i] for i in unique_labels]

    cm = confusion_matrix(true_cat_encoded, pred_class_idx, labels=unique_labels)
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=unique_names, yticklabels=unique_names)
    plt.title('Confusion Matrix (Attack Categories)')
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.tight_layout()
    plt.savefig('confusion_matrix.png', dpi=300)
    plt.show()

    print("\nCLASSIFICATION REPORT")
    print("="*70)
    report = classification_report(true_cat_encoded, pred_class_idx,
                                   labels=unique_labels,
                                   target_names=unique_names,
                                   digits=3,
                                   zero_division=0)
    print(report)

    # Save report to file
    with open("classification_report.txt", "w") as f:
        f.write(report)
    print("Classification report saved: classification_report.txt")

print("="*70)

# ============================= SUMMARY =============================
print("PREDICTION SUMMARY")
print("="*70)
print(f"Total Samples: {len(df):,}")
print(f"Normal (0): { (pred_attack == 0).sum():,} | Attack (1): { (pred_attack == 1).sum():,}")
print(f"Attack Rate: {pred_attack.mean()*100:.2f}%")
print("="*70)

# ============================= SHOW FIRST 10 =============================
print("SAMPLE PREDICTIONS (First 10)")
print("="*70)
print(results.head(10).to_string(index=True))
print("="*70)

# ============================= SAVE RESULTS =============================
save_path = INPUT_CSV.replace(".csv", "_predictions.csv")
results.to_csv(save_path, index=False)
print(f"Full predictions saved: {save_path}")
