from __future__ import annotations

import sys
from pathlib import Path
import json

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.config import METRICS_PATH
from src.bert_chat import train_bert_chat


def main() -> None:
    metrics = train_bert_chat()
    all_metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8")) if METRICS_PATH.exists() else {}
    all_metrics.update(metrics)
    METRICS_PATH.write_text(json.dumps(all_metrics, indent=2), encoding="utf-8")
    print("BERT chatbot intent training complete")
    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
