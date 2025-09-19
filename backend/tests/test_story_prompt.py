from app.llm_client import FakeLLM

def test_fake_llm_story_format():
    payload = {
        "period": {"start":"2025-08-01","end":"2025-08-31"},
        "totals": {"overall": 412.30, "small_total": 152.20, "small_pct": 0.37},
        "clusters": [
            {"merchant":"Foodpanda","count":6,"avg":8.30,"total":49.80},
            {"merchant":"Starbucks","count":5,"avg":6.00,"total":30.00}
        ]
    }
    story = FakeLLM().generate_leak_story(payload)
    assert "Small purchases account for" in story
    assert "Foodpanda" in story
