from flask import Flask, request, render_template, redirect, url_for, session
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use('Agg')  # Fix: Use non-interactive backend for Flask
import matplotlib.pyplot as plt
import os

app = Flask(__name__)
app.static_folder = 'graphs'
app.secret_key = "retail_secret_key"
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # Session lasts 1 hour

# Load trained model
model = joblib.load("model/xgb_model.joblib")

# ================= USER FILE =================
USER_FILE = "users.csv"

# Create user file if not exists
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["username", "password"]).to_csv(USER_FILE, index=False)

# ================= LOGIN =================
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        users = pd.read_csv(USER_FILE)

        valid_user = users[
            (users['username'] == user) & (users['password'] == pwd)
        ]

        if not valid_user.empty:
            session['logged_in'] = True
            session['user'] = user
            return redirect(url_for('home'))
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

# ================= REGISTER =================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        confirm = request.form['confirm']

        if pwd != confirm:
            return render_template("register.html", error="Passwords do not match")

        users = pd.read_csv(USER_FILE)

        if user in users['username'].values:
            return render_template("register.html", error="User already exists")

        users.loc[len(users)] = [user, pwd]
        users.to_csv(USER_FILE, index=False)

        return render_template(
            "register.html",
            success="Registration successful! Please login."
        )

    return render_template("register.html")

# ================= HOME =================
@app.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template("index.html")

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ================= UPLOAD & FORECAST =================
@app.route('/upload', methods=['POST'])
def upload_file():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    file = request.files['file']
    forecast_months = int(request.form['months'])

    file_path = "dataset/user_uploaded.xlsx"
    file.save(file_path)

    # ---------- READ DATA (FIXED) ----------
    if file.filename.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    df = df.dropna(subset=['units_sold'])

    # ---------- FEATURE ENGINEERING ----------
    df['lag_1'] = df['units_sold'].shift(1)
    df['lag_7'] = df['units_sold'].shift(7)
    df['roll_mean_7'] = df['units_sold'].rolling(7).mean()
    df['roll_mean_30'] = df['units_sold'].rolling(30).mean()
    df = df.dropna()

    X = df[['lag_1', 'lag_7', 'roll_mean_7', 'roll_mean_30']]
    y = df['units_sold']

    predictions = model.predict(X)

    # ---------- GRAPH 1 ----------
    plt.figure(figsize=(10, 5))
    plt.plot(df['date'], y, label="Actual Sales")
    plt.plot(df['date'], predictions, label="Predicted Sales")
    plt.legend()
    plt.title("Actual vs Predicted Sales")
    plt.grid(True)

    past_graph = "graphs/past_graph.png"
    plt.savefig(past_graph)
    plt.close()

    # ---------- FUTURE FORECAST ----------
    weeks = forecast_months * 4
    last_row = df.iloc[-1].copy()
    future_preds = []

    for _ in range(weeks):
        features = np.array([[last_row['lag_1'],
                               last_row['lag_7'],
                               last_row['roll_mean_7'],
                               last_row['roll_mean_30']]])
        pred = model.predict(features)[0]
        future_preds.append(pred)

        last_row['lag_7'] = last_row['lag_1']
        last_row['lag_1'] = pred

    future_df = pd.DataFrame({
        'Month': range(1, forecast_months + 1),
        'Predicted_Sales': (
            pd.Series(future_preds)
            .groupby(np.arange(len(future_preds)) // 4)
            .mean()
            .values
        )
    })

    # ---------- GRAPH 2 ----------
    plt.figure(figsize=(10, 5))
    plt.plot(future_df['Month'], future_df['Predicted_Sales'], marker='o')
    plt.title("Future Sales Forecast")
    plt.xlabel("Month")
    plt.ylabel("Predicted Sales")
    plt.grid(True)

    future_graph = "graphs/future_graph.png"
    plt.savefig(future_graph)
    plt.close()

    # ---------- PRODUCT-WISE CATEGORY (RESTORED) ----------
    product_table = []

    if 'product_category' in df.columns:
        summary = (
            df.groupby('product_category')['units_sold']
            .mean()
            .reset_index()
        )

        low = summary['units_sold'].quantile(0.33)
        high = summary['units_sold'].quantile(0.66)

        def classify(val):
            if val < low:
                return "Low"
            elif val < high:
                return "Medium"
            else:
                return "High"

        summary['Sales_Level'] = summary['units_sold'].apply(classify)
        product_table = summary.to_dict(orient='records')

    return render_template(
        "result.html",
        past_image="past_graph.png",
        future_image="future_graph.png",
        future_table=future_df.to_dict(orient='records'),
        product_table=product_table,
        months=forecast_months
    )

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False, threaded=True)
