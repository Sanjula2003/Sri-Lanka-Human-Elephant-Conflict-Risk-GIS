import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

# Load dataset
df = pd.read_csv("../data/elephant_conflict_risk.csv")

# Encode categorical columns
label_encoders = {}

categorical_columns = [
    "district",
    "season",
    "risk_level"
]

for col in categorical_columns:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le

# Features
X = df[
    [
        "district",
        "season",
        "elephant_sightings",
        "crop_damage_reports",
        "water_source_distance_km",
        "forest_cover_percent",
        "human_population_density",
        "previous_conflicts"
    ]
]

# Target
y = df["risk_level"]

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Save model
joblib.dump(model, "elephant_conflict_model.pkl")

# Save encoders
joblib.dump(label_encoders, "label_encoders.pkl")

print("Wildlife conflict model and encoders saved successfully.")