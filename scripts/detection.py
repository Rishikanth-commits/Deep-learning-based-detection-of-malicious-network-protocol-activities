# detection.py (FIXED: Handles missing 'id' and other features)
import torch
import torch.nn as nn
import joblib
import pandas as pd
import numpy as np
import os

# ================= PATHS =================
BASE_DIR = r"C:\Users\hp\Desktop\deep_learning_project"
PREPROCESSED_DIR = os.path.join(BASE_DIR, "scripts", "preprocessed")
MODEL_DIR = os.path.join(BASE_DIR, "scripts", "models")

X_TEST_PATH = os.path.join(BASE_DIR, "X_test_clean.csv")
Y_TEST_PATH = os.path.join(BASE_DIR, "y_test.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "CSV_Files", "clean_test_predictions.csv")

# Load preprocessors
scaler = joblib.load(os.path.join(PREPROCESSED_DIR, "scaler_selected.pkl"))
features = joblib.load(os.path.join(PREPROCESSED_DIR, "selected_features.pkl"))
le_dict = joblib.load(os.path.join(PREPROCESSED_DIR, "label_encoders.pkl"))
label_le = joblib.load(os.path.join(PREPROCESSED_DIR, "label_encoder_target.pkl"))

print(f"Model expects {len(features)} features: {features}")

# Model
class DNNClassifier(nn.Module):
    def __init__(self, i, o):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(i,512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(512,256), nn.BatchNorm1d(256), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(256,128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(128,64), nn.ReLU(), nn.Linear(64,o)
        )
    def forward(self, x): return self.network(x)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = DNNClassifier(len(features), len(label_le.classes_)).to(device)
model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "dnn_classifier_best.pth"), map_location=device))
model.eval()

# Load clean test data
X_test = pd.read_csv(X_TEST_PATH)
y_test = pd.read_csv(Y_TEST_PATH)
print(f"Loaded X_test: {X_test.shape}, y_test: {y_test.shape}")

# ================= FIX MISSING COLUMNS =================
# Add missing features (like 'id') with default values
for col in features:
    if col not in X_test.columns:
        if col == 'id':
            X_test[col] = range(100000, 100000 + len(X_test))  # Dummy IDs
        else:
            X_test[col] = 0 if X_test.dtypes.get(col, 'float64') != 'object' else 'Unknown'

# Reorder to match training
X_test_selected = X_test[features].copy()

print(f"Final selected shape: {X_test_selected.shape}")
print(f"Features used: {list(X_test_selected.columns)}")

# ================= ENCODE CATEGORICAL =================
for col in X_test_selected.select_dtypes(include=['object']).columns:
    if col in le_dict:
        le = le_dict[col]
        X_test_selected[col] = X_test_selected[col].astype(str)
        X_test_selected[col] = X_test_selected[col].apply(lambda x: x if x in le.classes_ else 'Unknown')
        if 'Unknown' not in le.classes_:
            le.classes_ = np.append(le.classes_, 'Unknown')
        X_test_selected[col] = le.transform(X_test_selected[col])

# ================= PREDICT =================
X_scaled = scaler.transform(X_test_selected.values.astype(np.float32))
X_tensor = torch.tensor(X_scaled, dtype=torch.float32).to(device)

with torch.no_grad():
    probs = torch.softmax(model(X_tensor), dim=1).cpu().numpy()
    preds = np.argmax(probs, axis=1)
    pred_labels = label_le.inverse_transform(preds)
    confidence = probs.max(axis=1)

# ================= RESULTS =================
results = pd.DataFrame({
    'True_Label': y_test.iloc[:, 0].values,  # Adjust if column name differs
    'Predicted': pred_labels,
    'Confidence': np.round(confidence, 4),
    'Correct': y_test.iloc[:, 0].values == pred_labels
})

# Add alerts
results['Alert'] = results.apply(
    lambda row: 'ALERT' if row['Predicted'] != 'Normal' and row['Confidence'] > 0.7 else '',
    axis=1
)

# Save
results.to_csv(OUTPUT_PATH, index=False)
print(f"\nResults saved: {OUTPUT_PATH}")

# Metrics
accuracy = results['Correct'].mean()
print(f"\nACCURACY: {accuracy*100:.2f}%")
print(f"Total samples: {len(results)}")
print(f"High-confidence alerts: {len(results[results['Alert'] == 'ALERT'])}")

# Show sample
print("\nSample predictions:")
print(results.head(10)[['True_Label', 'Predicted', 'Confidence', 'Alert']])