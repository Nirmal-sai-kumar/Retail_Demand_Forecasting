import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
from xgboost import XGBRegressor
import matplotlib.pyplot as plt
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")
GRAPHS_DIR = os.path.join(BASE_DIR, "..", "graphs")
MODEL_DIR = os.path.join(BASE_DIR, "..", "model")

os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(GRAPHS_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# -----------------------------
# 1. Load Dataset
# -----------------------------
file_path = os.path.join(DATASET_DIR, "retail_sales_forecasting.xlsx")
df = pd.read_excel(file_path)

# -----------------------------
# 2. Basic Cleaning
# -----------------------------
df["date"] = pd.to_datetime(df["date"])   # convert date column
df = df.sort_values("date")               # sort by date
df = df.dropna(subset=["units_sold"])     # remove missing sales rows

# -----------------------------
# 3. Feature Engineering
# -----------------------------

# Lag Features
df["lag_1"] = df["units_sold"].shift(1)
df["lag_7"] = df["units_sold"].shift(7)

# Rolling Features
df["roll_mean_7"] = df["units_sold"].rolling(window=7).mean()
df["roll_mean_30"] = df["units_sold"].rolling(window=30).mean()

df = df.dropna()  # remove first few rows without lag values

# -----------------------------
# 4. Train/Test Split
# -----------------------------
X = df[["lag_1", "lag_7", "roll_mean_7", "roll_mean_30"]]
y = df["units_sold"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False
)

# -----------------------------
# 5. Train Model
# -----------------------------
model = XGBRegressor(
    n_estimators=300,
    learning_rate=0.1,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
)

model.fit(X_train, y_train)

# -----------------------------
# 6. Evaluate Model
# -----------------------------
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))

print("\nModel Evaluation Results:")
print("MAE:", mae)
print("RMSE:", rmse)

# -----------------------------
# 7. Plot Actual vs Predicted
# -----------------------------
plt.figure(figsize=(10, 5))
plt.plot(y_test.values, label="Actual Sales")
plt.plot(y_pred, label="Predicted Sales")
plt.legend()
plt.title("Actual vs Predicted Sales")

plt.savefig(os.path.join(GRAPHS_DIR, "xgb_graph.png"))
plt.close()

# -----------------------------
# 8. Save Model
# -----------------------------
joblib.dump(model, os.path.join(MODEL_DIR, "xgb_model.joblib"))

print("\nModel and graph saved successfully.")
