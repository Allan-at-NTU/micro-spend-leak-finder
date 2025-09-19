import pandas as pd
from app.analyzer import normalize_dataframe, detect_small_transactions

def test_small_detection_marks_between_bounds():
    df = pd.DataFrame({
        "amount": [1.99, 2, 5, 15, 15.01],
        "description": ["a","b","c","d","e"]
    })
    ndf = normalize_dataframe(df, amount_col="amount", description_col="description")
    ndf = detect_small_transactions(ndf, 2.0, 15.0)
    # Only 2,5,15 should be small
    assert ndf["is_small"].tolist() == [False, True, True, True, False]
