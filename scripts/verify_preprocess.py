import joblib
import os

# Path where your preprocessors were saved
PREPROCESSED_DIR = r"C:\Users\hp\Desktop\deep_learning_project\scripts\preprocessed"
ENCODERS_PATH = os.path.join(PREPROCESSED_DIR, "label_encoders.pkl")

# Load encoders
le_dict = joblib.load(ENCODERS_PATH)

print("✅ Loaded label_encoders.pkl successfully!\n")

# Display all saved encoders
print("🔹 Keys found in le_dict:")
for key in le_dict.keys():
    print(f"  - {key}")

# Check specifically for attack_cat
if "attack_cat" in le_dict:
    print("\n🎯 'attack_cat' encoder FOUND!")
    print("Classes in 'attack_cat' encoder:")
    print(le_dict["attack_cat"].classes_)
else:
    print("\n❌ 'attack_cat' encoder NOT FOUND! Please re-run preprocess.py")
