# train_multihead_dnn.py  (FINAL - MULTIHEAD DNN)

import os
import joblib
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.metrics import accuracy_score
import warnings

# ============================= SUPPRESS WARNINGS =============================
warnings.filterwarnings("ignore")

# ============================= PATHS =============================
BASE = r"D:\multihead_dnn\CSV_Files\Training and Testing Sets"
TRAIN_CSV = os.path.join(BASE, "train_final.csv")
TEST_CSV  = os.path.join(BASE, "test_final.csv")
META_FILE = os.path.join(BASE, "preprocess_meta.joblib")

MODEL_DIR = r"D:\multihead_dnn\models"
os.makedirs(MODEL_DIR, exist_ok=True)

# ============================= LOAD DATA =============================
print("Loading data...")
train_df = pd.read_csv(TRAIN_CSV)
test_df  = pd.read_csv(TEST_CSV)
meta = joblib.load(META_FILE)

feat_cols = meta['feat_cols']
classes = meta['attack_classes']
n_classes = len(classes)

print(f"Features: {len(feat_cols)} | Classes: {n_classes}")

# ============================= PREPARE DATA =============================
X_train = torch.tensor(train_df[feat_cols].values, dtype=torch.float32)
X_test  = torch.tensor(test_df[feat_cols].values, dtype=torch.float32)

y_train_bin = torch.tensor(train_df['label'].values, dtype=torch.float32)
y_test_bin  = torch.tensor(test_df['label'].values, dtype=torch.float32)

y_train_multi = torch.tensor(train_df['attack_cat'].values, dtype=torch.long)
y_test_multi  = torch.tensor(test_df['attack_cat'].values, dtype=torch.long)

input_dim = X_train.shape[1]

# ============================= MODEL =============================
class MultiHeadDNN(nn.Module):
    def __init__(self, input_dim, n_classes):
        super(MultiHeadDNN, self).__init__()

        # Shared layers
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

        # Binary head
        self.binary_head = nn.Linear(128, 1)

        # Multi-class head
        self.multi_head = nn.Linear(128, n_classes)

    def forward(self, x):
        shared_out = self.shared(x)
        bin_out = torch.sigmoid(self.binary_head(shared_out))
        multi_out = self.multi_head(shared_out)
        return bin_out, multi_out


model = MultiHeadDNN(input_dim, n_classes)

# ============================= LOSS & OPTIMIZER =============================
criterion_bin = nn.BCELoss()
criterion_multi = nn.CrossEntropyLoss()

optimizer = optim.Adam(model.parameters(), lr=0.001)

# ============================= TRAINING =============================
print("Training Multi-Head DNN...")
epochs = 30
batch_size = 2048

for epoch in range(epochs):
    model.train()

    permutation = torch.randperm(X_train.size(0))

    for i in range(0, X_train.size(0), batch_size):
        indices = permutation[i:i+batch_size]
        batch_x = X_train[indices]
        batch_y_bin = y_train_bin[indices].unsqueeze(1)
        batch_y_multi = y_train_multi[indices]

        optimizer.zero_grad()

        pred_bin, pred_multi = model(batch_x)

        loss_bin = criterion_bin(pred_bin, batch_y_bin)
        loss_multi = criterion_multi(pred_multi, batch_y_multi)

        loss = loss_bin + loss_multi
        loss.backward()
        optimizer.step()

    print(f"Epoch [{epoch+1}/{epochs}] Loss: {loss.item():.4f}")

# ============================= SAVE MODEL =============================
torch.save(model.state_dict(), os.path.join(MODEL_DIR, "multihead_dnn.pth"))

# ============================= EVALUATION =============================
model.eval()
with torch.no_grad():
    pred_bin_test, pred_multi_test = model(X_test)

# Binary accuracy
pred_bin_label = (pred_bin_test.numpy() > 0.5).astype(int)
acc_bin = accuracy_score(y_test_bin.numpy(), pred_bin_label)

# Multi-class accuracy
pred_multi_label = torch.argmax(pred_multi_test, dim=1).numpy()
acc_multi = accuracy_score(y_test_multi.numpy(), pred_multi_label)

print(f"\nMULTIHEAD DNN BINARY ACCURACY: {acc_bin*100:.2f}%")
print(f"MULTIHEAD DNN MULTI-CLASS ACCURACY: {acc_multi*100:.2f}%")

# ============================= SAVE META =============================
joblib.dump({
    'feat_cols': feat_cols,
    'classes': classes
}, os.path.join(MODEL_DIR, "meta.joblib"))

print(f"\nModel saved in: {MODEL_DIR}")
print("   - multihead_dnn.pth")
print("   - meta.joblib")
