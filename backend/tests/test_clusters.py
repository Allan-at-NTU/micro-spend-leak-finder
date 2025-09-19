import pandas as pd
from app.analyzer import normalize_dataframe, detect_small_transactions, cluster_small_spends

def test_cluster_counts_and_totals():
    df = pd.DataFrame({
        "amount": [5, 6, 7, 20],
        "description": ["Starbucks", "Starbucks #2", "Foodpanda order", "Rent"]
    })
    ndf = normalize_dataframe(df, "amount", "description")
    ndf = detect_small_transactions(ndf, 2.0, 15.0)
    clusters = cluster_small_spends(ndf)
    assert any(c["merchant"].startswith("Starbucks") and c["count"] == 2 for c in clusters)
    assert any(c["merchant"].startswith("Foodpanda") and c["count"] == 1 for c in clusters)
