import json
import pandas as pd
from typing import List, Dict

def save_to_json(data: List[Dict], filepath: str = "output.json"):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def save_to_csv(data: List[Dict], filepath: str = "output.csv"):
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)

def save_to_text_report(data: List[Dict], filepath: str = "report.txt"):
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("--- LLM Data Pipeline Processing Report ---\n\n")
        for idx, item in enumerate(data):
            f.write(f"Source: {item.get('source', 'Unknown')}\n")
            f.write(f"Summary: {item.get('summary', 'N/A')}\n")
            f.write(f"Sentiment: {item.get('sentiment', 'N/A')} (Confidence: {item.get('sentiment_confidence', 0)})\n")
            f.write(f"Entities: {', '.join(item.get('key_entities', []))}\n")
            f.write("Questions:\n")
            for q in item.get('relevant_questions', []):
                f.write(f"  - {q}\n")
            f.write("-" * 40 + "\n")