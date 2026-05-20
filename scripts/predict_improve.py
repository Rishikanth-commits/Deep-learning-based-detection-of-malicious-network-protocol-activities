# predict_multihead.py  (FINAL - MULTIHEAD DNN - NO WARNINGS)

import torch
import torch.nn as nn
import pandas as pd
import joblib
import numpy as np
import glob
import argparse
import os
import warnings

# ============================= SUPPRESS WARNINGS =============================
warnings.filterwarnings("ignore")

# ============================= SAFE LATEST FILE =============================
def get_latest_file(pattern):
    files = glob.glob(pattern)
    if not files:
        raise FileNotFoundError(f"No files found: {pattern}")
    return max(files, key=os.path.getctime)

# ============================= CLI =============================
parser = argparse.ArgumentParser()
parser.add_argument("--input", type=str, help="Path to input CSV")
args = parser.parse_args()

# ============================= PATHS =============================
BASE = r"D:\multihead_dnn"

SAMPLE_DIR = os.path.join(BASE, "CSV_Files", "Training and Testing Sets", "sample_tests")
PATTERN = os.path.join(SAMPLE_DIR, "sample_test_1.csv")

MODEL_DIR = os.path.join(BASE, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "multihead_dnn.pth")
META_PATH = os.path.join(MODEL_DIR, "meta.joblib")

# ============================= SELECT INPUT =============================
try:
    if args.input and os.path.isfile(args.input):
        INPUT_CSV = args.input
        print(f"Using provided file: {os.path.basename(INPUT_CSV)}")
    else:
        INPUT_CSV = get_latest_file(PATTERN)
        print(f"Using latest sample: {os.path.basename(INPUT_CSV)}")
except FileNotFoundError as e:
    print(f"ERROR: {e}")
    exit(1)

# ============================= CHECK FILES =============================
for path, name in [(MODEL_PATH, "MultiHead Model"), (META_PATH, "Meta File")]:
    if not os.path.exists(path):
        print(f"ERROR: {name} not found: {path}")
        print("→ Run `python train_multihead_dnn.py` first!")
        exit(1)

# ============================= LOAD META =============================
meta = joblib.load(META_PATH)
feat_cols = meta['feat_cols']
classes = meta['classes']
n_classes = len(classes)

# ============================= LOAD DATA =============================
df = pd.read_csv(INPUT_CSV)

# Ensure correct column order
X = df[feat_cols].values
X_tensor = torch.tensor(X, dtype=torch.float32)

# ============================= MODEL DEFINITION =============================
class MultiHeadDNN(nn.Module):
    def __init__(self, input_dim, n_classes):
        super(MultiHeadDNN, self).__init__()

        self.shared = nn.Sequential(
            nn.Linear(input_dim, 512),
            nn.BatchNorm1d(512),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(512, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(256, 128),
            nn.ReLU()
        )

        self.binary_head = nn.Linear(128, 1)
        self.multi_head = nn.Linear(128, n_classes)

    def forward(self, x):
        shared_out = self.shared(x)
        bin_out = torch.sigmoid(self.binary_head(shared_out))
        multi_out = self.multi_head(shared_out)
        return bin_out, multi_out


# ============================= LOAD MODEL =============================
model = MultiHeadDNN(len(feat_cols), n_classes)
model.load_state_dict(torch.load(MODEL_PATH, map_location='cpu'))
model.eval()

# ============================= PREDICT =============================
with torch.no_grad():
    pred_bin_prob, pred_multi_logits = model(X_tensor)

# Binary prediction
prob_bin = pred_bin_prob.numpy().flatten()
pred_bin = (prob_bin > 0.5).astype(int)

# Multi-class prediction
pred_multi_idx = torch.argmax(pred_multi_logits, dim=1).numpy()
pred_multi_cat = [classes[i] for i in pred_multi_idx]

# ============================= SAVE RESULTS =============================
results = pd.DataFrame({
    'Prob_Attack': prob_bin.round(4),
    'Pred_Attack': pred_bin,
    'Pred_Attack_Type': pred_multi_cat
})

save_path = INPUT_CSV.replace(".csv", "_multihead_pred.csv")
results.to_csv(save_path, index=False)

print(f"\nPredictions saved: {save_path}")
print(f"Attacks detected: {pred_bin.sum()}/{len(df)} ({pred_bin.mean()*100:.1f}%)")
