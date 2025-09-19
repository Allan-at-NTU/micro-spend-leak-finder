from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import pandas as pd
import io
import uuid
import os
from .llm_client import LLMClient, FakeLLM
from .analyzer import normalize_dataframe, detect_small_transactions, cluster_small_spends, compute_totals

# In-memory store for demo; swap with persistent store if needed.
DATASETS: Dict[str, Dict[str, Any]] = {}

class UploadResponse(BaseModel):
    dataset_id: str
    preview: List[Dict[str, Any]]

class AnalyzeRequest(BaseModel):
    amount_col: str
    description_col: str
    date_col: Optional[str] = None
    category_col: Optional[str] = None
    small_min: float = 2.0
    small_max: float = 15.0

class NLQRequest(BaseModel):
    query: str

class InsightsResponse(BaseModel):
    period: Dict[str, Optional[str]]
    totals: Dict[str, float]
    clusters: List[Dict[str, Any]]
    story: str

def create_app() -> FastAPI:
    app = FastAPI(title="Micro-Spend Leak Finder", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.post("/api/upload_csv", response_model=UploadResponse)
    async def upload_csv(file: UploadFile = File(...)):
        if not file.filename.lower().endswith(".csv"):
            raise HTTPException(status_code=400, detail="Please upload a CSV file.")
        content = await file.read()
        try:
            df = pd.read_csv(io.BytesIO(content))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {e}")

        dataset_id = str(uuid.uuid4())
        DATASETS[dataset_id] = {"raw_df": df, "normalized": None, "insights": None}
        preview = df.head(20).to_dict(orient="records")
        return UploadResponse(dataset_id=dataset_id, preview=preview)

    @app.post("/api/analyze/{dataset_id}", response_model=InsightsResponse)
    async def analyze(dataset_id: str, req: AnalyzeRequest):
        if dataset_id not in DATASETS:
            raise HTTPException(status_code=404, detail="dataset_id not found")

        raw_df = DATASETS[dataset_id]["raw_df"].copy()
        ndf = normalize_dataframe(
            raw_df,
            amount_col=req.amount_col,
            description_col=req.description_col,
            date_col=req.date_col,
            category_col=req.category_col
        )

        ndf = detect_small_transactions(ndf, req.small_min, req.small_max)
        clusters = cluster_small_spends(ndf)
        totals = compute_totals(ndf)

        # Prepare payload for LLM
        payload = {
            "period": {"start": ndf["date"].min().strftime("%Y-%m-%d") if "date" in ndf and pd.notnull(ndf["date"]).any() else None,
                       "end": ndf["date"].max().strftime("%Y-%m-%d") if "date" in ndf and pd.notnull(ndf["date"]).any() else None},
            "totals": totals,
            "clusters": clusters
        }

        api_key = os.environ.get("OPENAI_API_KEY")
        llm = LLMClient(api_key=api_key) if api_key else FakeLLM()
        story = llm.generate_leak_story(payload)

        DATASETS[dataset_id]["normalized"] = ndf
        DATASETS[dataset_id]["insights"] = {"period": payload["period"], "totals": totals, "clusters": clusters, "story": story}

        return InsightsResponse(period=payload["period"], totals=totals, clusters=clusters, story=story)

    @app.get("/api/insights/{dataset_id}", response_model=InsightsResponse)
    async def get_insights(dataset_id: str):
        if dataset_id not in DATASETS or DATASETS[dataset_id]["insights"] is None:
            raise HTTPException(status_code=404, detail="No insights for this dataset yet. Run /api/analyze first.")
        ins = DATASETS[dataset_id]["insights"]
        return InsightsResponse(period=ins["period"], totals=ins["totals"], clusters=ins["clusters"], story=ins["story"])

    @app.post("/api/nlq/{dataset_id}")
    async def nlq(dataset_id: str, req: NLQRequest):
        if dataset_id not in DATASETS or DATASETS[dataset_id]["normalized"] is None:
            raise HTTPException(status_code=404, detail="Dataset not ready. Upload & analyze first.")
        df = DATASETS[dataset_id]["normalized"]
        q = req.query.lower()

        # Very naive NLQ to illustrate
        if "coffee" in q or "starbucks" in q:
            mask = df["normalized_merchant"].str.contains("coffee|starbucks", case=False, na=False)
            total = float(df.loc[mask, "amount"].abs().sum())
            return {"answer": total, "unit": "SGD", "explanation": "Sum of amounts containing 'coffee' or 'Starbucks'."}
        elif "food" in q or "foodpanda" in q or "deliveroo" in q or "grabfood" in q:
            mask = df["normalized_merchant"].str.contains("food|foodpanda|deliveroo|grabfood", case=False, na=False)
            total = float(df.loc[mask, "amount"].abs().sum())
            return {"answer": total, "unit": "SGD", "explanation": "Sum of amounts for food-related merchants."}
        else:
            # Fallback: total small spend
            small_total = float(df.loc[df["is_small"] == True, "amount"].abs().sum())
            return {"answer": small_total, "unit": "SGD", "explanation": "Total across small transactions (fallback)."}

    # Serve frontend if built (optional in local dev)
    frontend_dir = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
    if os.path.isdir(frontend_dir):
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="static")

    return app

app = create_app()
