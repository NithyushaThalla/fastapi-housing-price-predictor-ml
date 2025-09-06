from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor

app = FastAPI()

# Static files + templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Load dataset safely
try:
    data = pd.read_csv("Cleaned_Datasets.csv")
    data['PRICE_IN_LACS'] = pd.to_numeric(data['PRICE_IN_LACS'], errors='coerce')
    data.dropna(subset=['BHK_NO','SQUARE_FT','BATH','BALCONY','LATITUDE','LONGITUDE','PRICE_IN_LACS'], inplace=True)
except Exception as e:
    print("Dataset load error:", e)
    data = pd.DataFrame(columns=['BHK_NO','SQUARE_FT','BATH','BALCONY','LATITUDE','LONGITUDE','PRICE_IN_LACS'])

X = data[['BHK_NO','SQUARE_FT','BATH','BALCONY','LATITUDE','LONGITUDE']]
y = data['PRICE_IN_LACS']

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Models
models = {
    "Ridge Regression": Ridge(alpha=1.0),
    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
    "Gradient Boosting": GradientBoostingRegressor(random_state=42),
    "XGBoost": XGBRegressor(objective='reg:squarederror', random_state=42)
}

# Train all models
trained_models = {name: model.fit(X_scaled, y) for name, model in models.items()}

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "results": None})

@app.post("/predict")
async def predict(
    request: Request,
    BHK_NO: int = Form(...),
    SQUARE_FT: int = Form(...),
    BATH: int = Form(...),
    BALCONY: int = Form(...),
    LATITUDE: float = Form(...),
    LONGITUDE: float = Form(...)
):
    try:
        user_df = pd.DataFrame([[BHK_NO, SQUARE_FT, BATH, BALCONY, LATITUDE, LONGITUDE]], columns=X.columns)
        user_scaled = scaler.transform(user_df)

        results = {name: round(float(model.predict(user_scaled)[0]), 2) for name, model in trained_models.items()}
        best_model = max(results, key=results.get)

    except Exception as e:
        print("Prediction error:", e)
        results = {}
        best_model = None

    return templates.TemplateResponse("index.html", {"request": request, "results": results, "best_model": best_model})
