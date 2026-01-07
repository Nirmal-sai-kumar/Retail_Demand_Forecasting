# 🛒 Retail Demand Forecasting System

This repository contains a **Docker-ready, multi-service web app** for retail demand forecasting:

- **backend**: Node/Express (serves the UI + auth + upload API) on `http://localhost:5000`
- **ml-python**: Flask ML inference service on `http://localhost:5001`

It also includes a **legacy single-container Flask app** (root `app.py` + `templates/`) kept for reference/manual runs.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [System Requirements](#-system-requirements)
- [Installation Guide](#-installation-guide)
- [Running the Application](#-running-the-application)
- [Usage Guide](#-usage-guide)
- [Dataset Format](#-dataset-format)
- [Technical Details](#-technical-details)
- [Troubleshooting](#-troubleshooting)
- [Known Issues & Fixes](#-known-issues--fixes)

---

## 🎯 Overview

This project provides an end-to-end solution for retail demand forecasting:

1. **User Authentication** - Login/Register system with CSV-based user storage
2. **Data Upload** - Upload Excel/CSV sales data
3. **ML Prediction** - XGBoost model predicts future sales
4. **Visualization** - Graphical representation of actual vs predicted sales
5. **Category Analysis** - Product-wise sales categorization (Low/Medium/High)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 User Authentication | Secure login/register system |
| 📊 Sales Forecasting | 1-12 months future prediction |
| 📈 Interactive Graphs | Actual vs Predicted visualization |
| 📁 Multiple Formats | Supports `.xlsx` and `.csv` files |
| 🏷️ Product Categories | Classifies products by sales performance |
| 🤖 XGBoost Model | Pre-trained ML model for accurate predictions |

---

## 📁 Project Structure

```
Retail_Demand_Forecasting/
│
├── docker-compose.yml
├── README.md
├── users.csv
│
├── backend-node/             # Node/Express backend (UI + auth + upload API)
├── ml-python/                # Flask ML service (predict + graphs)
├── frontend/                 # Static UI pages served by backend (login/register/upload/result)
│
├── dataset/
│   └── retail_sales_forecasting.xlsx   # Sample dataset
├── graphs/                   # Generated graphs (PNG)
├── model/
│   └── xgb_model.joblib      # Pre-trained XGBoost model
│
├── app.py                    # Legacy Flask monolith (optional/manual)
├── templates/                # Templates for legacy Flask monolith
├── ml_model_xgb.py           # Training script (legacy/manual)
└── requirements.txt          # Python dependencies (legacy/manual)
```

---

## 💻 System Requirements

| Requirement | Version |
|-------------|---------|
| Python | 3.8 or higher |
| pip | Latest version |
| Operating System | Windows / macOS / Linux |
| RAM | Minimum 4GB |
| Storage | 500MB free space |

---

## 🔧 Installation Guide

### Step 1: Clone or Download the Project

```bash
# If using Git
git clone <repository-url>
cd Retail_Demand_Forecasting

# Or download and extract the ZIP file
```

### Step 2: Open in VS Code (Recommended)

```bash
code .
```

### Step 3: Open Terminal in VS Code

- Press `` Ctrl + ` `` or go to **Terminal → New Terminal**

### Step 4: Verify Python Installation

```bash
python --version
```

Expected output: `Python 3.x.x`

### Step 5: Create Virtual Environment

```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

### Step 6: Activate Virtual Environment

```bash
# Windows (Command Prompt)
venv\Scripts\activate

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

You should see `(venv)` at the beginning of your terminal prompt.

### Step 7: Select Python Interpreter in VS Code

1. Press `Ctrl + Shift + P`
2. Type: `Python: Select Interpreter`
3. Choose: `.\venv\Scripts\python.exe`

### Step 8: Install Dependencies

```bash
pip install -r requirements.txt
```

**Or install manually:**

```bash
pip install flask pandas numpy matplotlib seaborn scikit-learn joblib openpyxl xgboost
```

### Step 9: Verify Installation

```bash
pip list
```

---

## 🚀 Running the Application

## 🐳 Run with Docker (Multi-container)

This repository also includes a Docker Compose setup:

- **backend** (Node/Express UI + API) at `http://localhost:5000`
- **ml-python** (Flask ML service) at `http://localhost:5001`

### Prerequisites (Windows)

1. Install **Docker Desktop**
2. Enable **WSL2 backend** in Docker Desktop settings
3. Ensure Docker is using the **desktop-linux** context (Linux containers)

Verify Docker is working:

```bash
docker version
```

### Start the stack

From the project root (same folder as `docker-compose.yml`):

```bash
docker compose up --build
```

Open:

- UI + Backend API: `http://localhost:5000`

Optional checks:

- ML health: `http://localhost:5001/health`

Stop:

```bash
docker compose down
```

### Option 1: Run Flask Application (Normal Use)

```bash
# Make sure virtual environment is activated
python app.py
```

**Expected Output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Option 2: Retrain the Model (Optional)

Only run this if you want to retrain the XGBoost model:

```bash
python ml_model_xgb.py
```

### Step: Access the Application

1. Open your web browser
2. Go to: **http://127.0.0.1:5000**
3. Login or Register to start

### Stop the Server

Press `Ctrl + C` in the terminal.

---

## 📖 Usage Guide

### 1. Registration (First Time Users)

1. Click **"Register"** on login page
2. Enter username, password, and confirm password
3. Click **Register**
4. Go back to login

### 2. Login

1. Enter your credentials
2. Click **Login**
3. You'll be redirected to the home page

### 3. Upload Dataset & Generate Forecast

1. Click **"Choose File"** and select your sales data (`.xlsx` or `.csv`)
2. Select forecast duration (1-12 months)
3. Click **"Generate Forecast"**

### 4. View Results

- **Graph 1:** Actual vs Predicted Sales
- **Graph 2:** Future Sales Forecast
- **Table 1:** Monthly Forecast Summary
- **Table 2:** Product-wise Sales Category (if available)

### 5. Logout

Click **"Logout"** in the navbar to end your session.

---

## 📊 Dataset Format

Your upload file **MUST** contain these columns:

| Column Name | Type | Description |
|-------------|------|-------------|
| `date` | Date | Sales date (YYYY-MM-DD format) |
| `units_sold` | Integer/Float | Number of units sold |
| `product_category` | String | (Optional) Product category name |

### Sample Data:

| date | units_sold | product_category |
|------|------------|------------------|
| 2024-01-01 | 150 | Electronics |
| 2024-01-02 | 200 | Clothing |
| 2024-01-03 | 175 | Electronics |

---

## 🔬 Technical Details

### Machine Learning Model

| Parameter | Value |
|-----------|-------|
| Algorithm | XGBoost Regressor |
| n_estimators | 300 |
| learning_rate | 0.1 |
| max_depth | 6 |
| subsample | 0.8 |
| Test Size | 20% |

### Features Used for Prediction

| Feature | Description |
|---------|-------------|
| `lag_1` | Sales from 1 day ago |
| `lag_7` | Sales from 7 days ago |
| `roll_mean_7` | 7-day rolling average |
| `roll_mean_30` | 30-day rolling average |

### Application Flow

```
User Login → Upload Dataset → Feature Engineering → Model Prediction → Generate Graphs → Display Results
```

---

## ❓ Troubleshooting

### Issue 1: `ModuleNotFoundError`

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue 2: Virtual Environment Not Activating (PowerShell)

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

### Issue 3: Port 5000 Already in Use

**Solution:**
```bash
# Find and kill the process (Windows)
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F

# Or change port in app.py
app.run(debug=True, port=5001)
```

### Issue 4: Model File Not Found

**Solution:**
```bash
python ml_model_xgb.py
```

### Issue 5: Excel File Reading Error

**Solution:**
```bash
pip install openpyxl
```

### Issue 6: Docker build fails while pulling base images (node/python)

If you see an error similar to:

> `Docker Desktop has no HTTPS proxy ... failed to resolve source metadata ... dial tcp ...:443`

It usually means your network requires a proxy (corporate/university Wi-Fi) **or** the registry endpoints are blocked (often IPv6-related).

**Fix 1 (proxy):** Docker Desktop → Settings → Resources → Proxies

- Enable proxy (or “Use system proxy”) and set `HTTP_PROXY` / `HTTPS_PROXY`
- Set `NO_PROXY=localhost,127.0.0.1,backend,ml-python`
- Apply & restart Docker Desktop

**Fix 2 (IPv6):** Disable IPv6 on your Windows network adapter, then restart Docker Desktop.

**Check:**

```bash
docker pull node:18-alpine
docker pull python:3.10-slim
docker pull nginx:alpine
```

---

## ⚠️ Known Issues & Fixes

### Issue: Flask Stops Working / Matplotlib Thread Error

**Error Message:**
```
Starting a Matplotlib GUI outside of the main thread will likely fail.
RuntimeError: main thread is not in main loop
```

**Cause:** Matplotlib tries to use a GUI backend in Flask's threaded environment.

**Fix:** Add this at the top of `app.py` (after imports):

```python
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
```

### Issue: Session Timeout

**Fix:** Add to `app.py` after `app.secret_key`:

```python
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
```

---

## 📝 Quick Reference Commands

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py

# Train model (optional)
python ml_model_xgb.py

# Deactivate virtual environment
deactivate

# Generate requirements.txt (for developers)
pip freeze > requirements.txt
```

---

## 🔄 Do I Need to Install Dependencies Every Time?

| Scenario | Install Required? |
|----------|-------------------|
| Same computer, same virtual environment | ❌ No |
| New computer | ✅ Yes |
| Deleted virtual environment | ✅ Yes |
| Different Python version | ✅ Yes |

**Remember:** Always activate the virtual environment before running the app!

---

## 👥 Default Test Credentials

| Username | Password |
|----------|----------|
| admin | admin123 |

---

## 📜 License

This project is for educational purposes.

---

## 🤝 Contributing

Feel free to fork this project and submit pull requests for improvements.

---

**Happy Forecasting! 📈**
