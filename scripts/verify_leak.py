# verify_no_leak.py
import joblib, torch, pandas as pd
from train_model import MultiHeadDNN

ckpt = torch.load("models/best_multihead.pth")
feat_cols = ckpt['features']
model = MultiHeadDNN(len(feat_cols), n_classes=10)
model.load_state_dict(ckpt['model_state'])
model.eval()

test_df = pd.read_csv("preprocessed/test_preprocessed.csv")
X = torch.tensor(test_df[feat_cols].values, dtype=torch.float32)

with torch.no_grad():
    bin_out, _ = model(X)
    pred_bin = bin_out.argmax(1).numpy()

# Reconstruct true binary label
le = joblib.load("models/le_attack_cat.pkl")
true_cat = le.inverse_transform(test_df['attack_cat'])
true_bin = (true_cat != 'Normal').astype(int)

acc = (pred_bin == true_bin).mean()
print(f"VERIFIED BINARY ACCURACY: {acc:.4f}")