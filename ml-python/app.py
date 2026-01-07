import os
import uuid
from flask import Flask, jsonify, request
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")
GRAPHS_DIR = os.path.join(BASE_DIR, "..", "graphs")
MODEL_DIR = os.path.join(BASE_DIR, "..", "model")

os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(GRAPHS_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, "xgb_model.joblib")

# Lazy-loaded model container
_model = None


def get_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "Model file not found. Please train the model via ml_model_xgb.py before predicting."
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def load_dataframe(filename: str) -> pd.DataFrame:
    file_path = os.path.join(DATASET_DIR, filename)
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset file not found: {filename}")

    if filename.lower().endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # Normalize columns and clean data
    df.columns = df.columns.str.strip().str.lower()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df = df.dropna(subset=["units_sold"])

    # Feature engineering (same logic as original app)
    df["lag_1"] = df["units_sold"].shift(1)
    df["lag_7"] = df["units_sold"].shift(7)
    df["roll_mean_7"] = df["units_sold"].rolling(7).mean()
    df["roll_mean_30"] = df["units_sold"].rolling(30).mean()
    df = df.dropna()

    return df


def generate_predictions(df: pd.DataFrame, months: int):
    model = get_model()

    X = df[["lag_1", "lag_7", "roll_mean_7", "roll_mean_30"]]
    y = df["units_sold"]

    predictions = model.predict(X.to_numpy())

    # Past graph
    run_id = uuid.uuid4().hex
    past_image_name = f"past_graph_{run_id}.png"
    past_image_path = os.path.join(GRAPHS_DIR, past_image_name)

    plt.figure(figsize=(10, 5))
    # Plotting can be a bottleneck for large datasets; downsample only for rendering.
    plot_df = df
    plot_y = y
    plot_pred = predictions
    if len(df) > 5000:
        step = max(1, len(df) // 2000)
        plot_df = df.iloc[::step]
        plot_y = y.iloc[::step]
        plot_pred = predictions[::step]

    plt.plot(plot_df["date"], plot_y, label="Actual Sales")
    plt.plot(plot_df["date"], plot_pred, label="Predicted Sales")
    plt.legend()
    plt.title("Actual vs Predicted Sales")
    plt.grid(True)
    plt.savefig(past_image_path)
    plt.close()

    # Future forecast
    weeks = months * 4
    last_row = df.iloc[-1].copy()
    future_preds = []

    for _ in range(weeks):
        features = np.array(
            [
                [
                    last_row["lag_1"],
                    last_row["lag_7"],
                    last_row["roll_mean_7"],
                    last_row["roll_mean_30"],
                ]
            ]
        )
        pred = model.predict(features)[0]
        future_preds.append(pred)

        last_row["lag_7"] = last_row["lag_1"]
        last_row["lag_1"] = pred

    future_df = pd.DataFrame(
        {
            "Month": range(1, months + 1),
            "Predicted_Sales": (
                pd.Series(future_preds)
                .groupby(np.arange(len(future_preds)) // 4)
                .mean()
                .values
            ),
        }
    )

    future_image_name = f"future_graph_{run_id}.png"
    future_image_path = os.path.join(GRAPHS_DIR, future_image_name)

    plt.figure(figsize=(10, 5))
    plt.plot(future_df["Month"], future_df["Predicted_Sales"], marker="o")
    plt.title("Future Sales Forecast")
    plt.xlabel("Month")
    plt.ylabel("Predicted Sales")
    plt.grid(True)
    plt.savefig(future_image_path)
    plt.close()

    product_table = []
    if "product_category" in df.columns:
        summary = df.groupby("product_category")["units_sold"].mean().reset_index()
        low = summary["units_sold"].quantile(0.33)
        high = summary["units_sold"].quantile(0.66)

        def classify(val):
            if val < low:
                return "Low"
            elif val < high:
                return "Medium"
            return "High"

        summary["Sales_Level"] = summary["units_sold"].apply(classify)
        product_table = summary.to_dict(orient="records")

    return {
        "past_image": past_image_name,
        "future_image": future_image_name,
        "future_table": future_df.to_dict(orient="records"),
        "product_table": product_table,
    }


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/", methods=["GET"])
def index():
    return jsonify({"service": "ml-python", "status": "running", "health": "/health"})


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    filename = payload.get("filename")
    months = payload.get("months")

    if not filename:
        return jsonify({"error": "filename is required"}), 400
    if months is None:
        return jsonify({"error": "months is required"}), 400

    try:
        months = int(months)
    except (TypeError, ValueError):
        return jsonify({"error": "months must be an integer"}), 400

    if months < 1 or months > 12:
        return jsonify({"error": "months must be between 1 and 12"}), 400

    try:
        df = load_dataframe(filename)
        result = generate_predictions(df, months)
        result["months"] = months
        result["filename"] = filename
        return jsonify(result)
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:  # pylint: disable=broad-except
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port)
