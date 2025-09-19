import os
import json
from typing import Dict, Any

class LLMClient:
    """
    Minimal OpenAI-compatible client wrapper.
    Replace with actual OpenAI SDK calls if desired.
    """
    def __init__(self, api_key: str | None):
        self.api_key = api_key

    def generate_leak_story(self, payload: Dict[str, Any]) -> str:
        # Placeholder: if real key exists, you'd call the provider here.
        # For now, just format a helpful summary so the app works end-to-end.
        return FakeLLM().generate_leak_story(payload)


class FakeLLM:
    """
    Deterministic, test-friendly fallback that generates a coherent 3–5 sentence story.
    """
    def generate_leak_story(self, payload: Dict[str, Any]) -> str:
        period = payload.get("period", {})
        start, end = period.get("start"), period.get("end")
        totals = payload.get("totals", {})
        clusters = payload.get("clusters", [])[:3]

        lines = []
        if start and end:
            lines.append(f"From {start} to {end}, you spent SGD {totals.get('overall', 0):.2f} in total.")
        else:
            lines.append(f"In this period, you spent SGD {totals.get('overall', 0):.2f} in total.")

        small_pct = totals.get("small_pct", 0)
        lines.append(f"Small purchases account for {small_pct*100:.0f}% (SGD {totals.get('small_total', 0):.2f}) of your discretionary spend.")

        if clusters:
            top_parts = []
            for c in clusters:
                top_parts.append(f"{c['merchant']} ({c['count']} ×, avg SGD {c['avg']:.2f}, total SGD {c['total']:.2f})")
            lines.append("Notable patterns include: " + "; ".join(top_parts) + ".")

        # Actionable suggestions
        if clusters:
            top = clusters[0]
            possible_save = min(2, top["count"]) * top["avg"]
            lines.append(f"Cutting just 1–2 of these '{top['merchant']}' purchases could save ~SGD {possible_save:.2f} next period.")
        lines.append("Try batching purchases or using campus dining to reduce delivery markups.")

        return " ".join(lines)
