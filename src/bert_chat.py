from __future__ import annotations

import re
from typing import Dict, List

import torch
from torch.utils.data import DataLoader, TensorDataset
from transformers import BertConfig, BertForSequenceClassification

from .config import BERT_CHAT_MODEL_PATH


INTENT_LABELS = [
    "summary",
    "allocation",
    "risk",
    "projection",
    "cashflow",
    "explanation",
    "market",
    "domain",
]
TRAINING_EXAMPLES = {
    "summary": [
        "how much should i invest",
        "suggest monthly amount",
        "what is my recommendation",
        "kitna invest karu",
    ],
    "allocation": [
        "show allocation",
        "where should i invest",
        "portfolio split",
        "asset mix",
        "how much in equity and debt",
    ],
    "risk": [
        "what is my risk",
        "am i conservative",
        "is this safe",
        "risk bucket",
        "can i take high risk",
    ],
    "projection": [
        "future value",
        "how much will my investment grow",
        "goal projection",
        "worth in ten years",
        "will i reach my corpus",
    ],
    "cashflow": [
        "free cash",
        "debt impact",
        "emergency fund",
        "expenses and debt",
        "am i ready to invest",
    ],
    "explanation": [
        "why this amount",
        "explain recommendation",
        "reason for suggestion",
        "how does the model decide",
    ],
    "market": [
        "stock trend",
        "stock market forecast",
        "market forecast",
        "what is the stock market forecast",
        "next day return",
        "lstm prediction",
        "nifty outlook",
    ],
    "domain": [
        "what is sip",
        "sip vs lumpsum",
        "mutual fund or etf",
        "what is index fund",
        "how does compounding work",
        "what is diversification",
        "should i pay loan first",
        "tax on investment",
        "inflation and real return",
        "when should i rebalance portfolio",
        "beginner investment plan",
        "mistakes to avoid while investing",
    ],
}


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_vocab() -> Dict[str, int]:
    words = sorted({word for examples in TRAINING_EXAMPLES.values() for text in examples for word in tokenize(text)})
    vocab = {"[PAD]": 0, "[UNK]": 1, "[CLS]": 2, "[SEP]": 3}
    vocab.update({word: index + 4 for index, word in enumerate(words)})
    return vocab


def encode(text: str, vocab: Dict[str, int], max_length: int = 24) -> List[int]:
    ids = [vocab["[CLS]"]]
    ids.extend(vocab.get(word, vocab["[UNK]"]) for word in tokenize(text))
    ids.append(vocab["[SEP]"])
    ids = ids[:max_length]
    return ids + [vocab["[PAD]"]] * (max_length - len(ids))


def train_bert_chat(model_path=BERT_CHAT_MODEL_PATH) -> dict:
    vocab = build_vocab()
    texts, labels = [], []
    for label, examples in TRAINING_EXAMPLES.items():
        for example in examples:
            texts.append(example)
            labels.append(INTENT_LABELS.index(label))

    x = torch.tensor([encode(text, vocab) for text in texts], dtype=torch.long)
    attention = (x != vocab["[PAD]"]).long()
    y = torch.tensor(labels, dtype=torch.long)
    dataset = TensorDataset(x, attention, y)

    config = BertConfig(
        vocab_size=len(vocab),
        hidden_size=64,
        num_hidden_layers=2,
        num_attention_heads=2,
        intermediate_size=128,
        num_labels=len(INTENT_LABELS),
    )
    model = BertForSequenceClassification(config)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)
    loader = DataLoader(dataset, batch_size=8, shuffle=True)

    model.train()
    for _ in range(35):
        for input_ids, attention_mask, label in loader:
            optimizer.zero_grad()
            loss = model(input_ids=input_ids, attention_mask=attention_mask, labels=label).loss
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        logits = model(input_ids=x, attention_mask=attention).logits
        accuracy = (logits.argmax(dim=1) == y).float().mean().item()

    torch.save(
        {
            "model_state": model.state_dict(),
            "config": config.to_dict(),
            "vocab": vocab,
            "labels": INTENT_LABELS,
            "metrics": {"bert_intent_training_accuracy": round(accuracy, 4)},
        },
        model_path,
    )
    return {"bert_intent_training_accuracy": round(accuracy, 4)}


def load_bert_chat(model_path=BERT_CHAT_MODEL_PATH) -> dict:
    checkpoint = torch.load(model_path, map_location="cpu")
    config = BertConfig(**checkpoint["config"])
    model = BertForSequenceClassification(config)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    checkpoint["model"] = model
    return checkpoint


def predict_intent(message: str, checkpoint: dict) -> str:
    vocab = checkpoint["vocab"]
    input_ids = torch.tensor([encode(message, vocab)], dtype=torch.long)
    attention_mask = (input_ids != vocab["[PAD]"]).long()
    with torch.no_grad():
        logits = checkpoint["model"](input_ids=input_ids, attention_mask=attention_mask).logits
    return checkpoint["labels"][int(logits.argmax(dim=1).item())]
