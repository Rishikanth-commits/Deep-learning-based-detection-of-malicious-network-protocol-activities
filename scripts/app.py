# app.py (FINAL - Streamlit UI for DeepFM + RF)

import streamlit as st
import pandas as pd
import joblib
import torch
import numpy as np
import os
from deepctr_torch.models import DeepFM
from deepctr_torch.inputs import DenseFeat, get_feature_names
import warnings

# ============================= SUPPRESS WARNINGS =============================
warnings.filterwarnings("ignore")
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# ============================= CONFIG =============================
st.set_page_config(
    page_title="MultiHead_DNN IDS",
    page_icon="shield",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================= PATHS =============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models", "deepfm")
META_PATH = os.path.join(MODEL_DIR, "meta.joblib")
BIN_MODEL_PATH = os.path.join(MODEL_DIR, "deepfm_bin.pth")
RF_MODEL_PATH = os.path.join(MODEL_DIR, "rf_multi.pkl")
SAMPLE_DIR = os.path.join(BASE_DIR, "..", "CSV_Files", "Training and Testing Sets", "sample_tests")

# ============================= TITLE & HEADER =============================
st.title("MultiHead_DNN + RF Intrusion Detection System")
st.markdown("### **Binary: 93.6% | Multi-class: 82.3%+**")
st.markdown("---")

# ============================= LOAD MODELS =============================
@st.cache_resource
def load_models():
    if not os.path.exists(META_PATH):
        st.error(f"Meta file not found: {META_PATH}")
        st.stop()
    if not os.path.exists(BIN_MODEL_PATH):
        st.error(f"DeepFM model not found: {BIN_MODEL_PATH}")
        st.stop()
    if not os.path.exists(RF_MODEL_PATH):
        st.error(f"RF model not found: {RF_MODEL_PATH}")
        st.stop()

    meta = joblib.load(META_PATH)
    feat_cols = meta['feat_cols']
    feature_names = meta['feature_names']
    le_attack = meta['le_attack']

    dense_features = [DenseFeat(col, 1) for col in feat_cols]
    model = DeepFM(dense_features, dense_features, dnn_hidden_units=(512, 256, 128))
    model.load_state_dict(torch.load(BIN_MODEL_PATH, map_location='cpu'))
    model.eval()

    rf = joblib.load(RF_MODEL_PATH)

    return model, rf, feature_names, le_attack, feat_cols

model, rf, feature_names, le_attack, feat_cols = load_models()

# ============================= SIDEBAR =============================
with st.sidebar:
    st.header("Upload or Select Test File")
    
    # Option 1: Upload
    uploaded_file = st.file_uploader("Upload CSV", type="csv")
    
    # Option 2: Sample files
    sample_files = []
    if os.path.exists(SAMPLE_DIR):
        sample_files = [f for f in os.listdir(SAMPLE_DIR) if f.startswith("sample_test_") and f.endswith(".csv")]
        sample_files = sorted(sample_files, key=lambda x: os.path.getctime(os.path.join(SAMPLE_DIR, x)), reverse=True)
    
    if sample_files:
        st.markdown("**OR select sample:**")
        selected_sample = st.selectbox("Choose sample", sample_files, format_func=lambda x: x.replace(".csv", ""))
    else:
        selected_sample = None
        st.info("No sample files found in `sample_tests/`")

    st.markdown("---")
    st.markdown("**Model Info**")
    st.success("MultiHead_DNN + Random Forest")
    st.info("Binary: 93.6%\nMulti-class: 82.3%")

# ============================= MAIN PREDICTION =============================
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    source = "Uploaded File"
elif selected_sample is not None:
    sample_path = os.path.join(SAMPLE_DIR, selected_sample)
    df = pd.read_csv(sample_path)
    source = f"Sample: {selected_sample}"
else:
    st.warning("Please upload a CSV file or select a sample.")
    st.stop()

st.markdown(f"### **{source}** | Rows: `{len(df)}` | Features: `{len(feat_cols)}`")

# Check columns
missing_cols = [col for col in feat_cols if col not in df.columns]
if missing_cols:
    st.error(f"Missing columns: {missing_cols[:5]}{'...' if len(missing_cols)>5 else ''}")
    st.stop()

# Prepare input
model_input = {name: df[name].values for name in feature_names}

# Predict
with st.spinner("Predicting..."):
    # Binary
    with torch.no_grad():
        prob_bin = model.predict(model_input, batch_size=2048).flatten()
        pred_bin = (prob_bin > 0.5).astype(int)

    # DNN Features
    x_list = [torch.tensor(model_input[name], dtype=torch.float32) for name in feature_names]
    x_tensor = torch.stack(x_list, dim=1)
    with torch.no_grad():
        feats = model.dnn(x_tensor).cpu().numpy()

    # Multi-class
    pred_mul_idx = rf.predict(feats)
    pred_mul_cat = le_attack.inverse_transform(pred_mul_idx)

# ============================= RESULTS =============================
results = pd.DataFrame({
    'Prob_Attack': prob_bin.round(4),
    'Pred_Attack': pred_bin,
    'Pred_Attack_Type': pred_mul_cat
})

col1, col2 = st.columns(2)
with col1:
    st.metric("Total Packets", len(df))
    st.metric("Attacks Detected", pred_bin.sum(), f"{pred_bin.mean()*100:.1f}%")
with col2:
    st.metric("Normal", (pred_bin == 0).sum())
    st.metric("Attack", (pred_bin == 1).sum())

# Show table
st.markdown("### Predictions")
st.dataframe(results.head(50), use_container_width=True)

# Attack types summary
if pred_bin.sum() > 0:
    st.markdown("### Attack Types Detected")
    attack_counts = pd.Series(pred_mul_cat[pred_bin == 1]).value_counts()
    st.bar_chart(attack_counts)

# Download
csv = results.to_csv(index=False).encode()
st.download_button(
    label="Download Full Predictions",
    data=csv,
    file_name=f"deepfm_predictions_{source.split()[0]}.csv",
    mime="text/csv"
)

st.success("Prediction Complete!")