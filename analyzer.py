from transformers import pipeline

MODEL_NAME = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
LOW_CONFIDENCE = 0.60

LABEL_MAP = {"label_0": "negative", "label_1": "neutral", "label_2": "positive"}

TOPIC_KEYWORDS = {
    "delivery": ["çatdır", "catdir", "kuryer", "gecik", "sifariş", "həftə",
                 "delivery", "shipping", "courier", "late"],
    "price":    ["qiymət", "qiymet", "baha", "ucuz", "endirim",
                 "price", "expensive", "cheap"],
    "service":  ["xidmət", "xidmet", "operator", "dəstək", "destek", "satıcı",
                 "service", "support", "staff"],
    "quality":  ["keyfiyyət", "keyfiyyet", "material", "zədəli", "xarab",
                 "quality", "broken", "defect"],
}

_clf = None


def get_model():
    global _clf
    if _clf is None:
        _clf = pipeline("sentiment-analysis", model=MODEL_NAME)
    return _clf


def preprocess(text):
    return " ".join(str(text).split())


def detect_topics(text):
    t = text.lower()
    return [topic for topic, words in TOPIC_KEYWORDS.items()
            if any(w in t for w in words)]


def analyze_review(text):
    clean = preprocess(text)
    result = get_model()(clean)[0]
    label = result["label"].lower()
    sentiment = LABEL_MAP.get(label, label)
    confidence = round(float(result["score"]), 2)
    return {
        "text": clean,
        "sentiment": sentiment,
        "topics": detect_topics(clean),
        "confidence": confidence,
        "needs_review": confidence < LOW_CONFIDENCE,
    }


def analyze_batch(texts):
    return [analyze_review(t) for t in texts]


if __name__ == "__main__":
    import json
    samples = [
        "Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir.",
        "Qiymət çox bahadır, xidmət də pisdir.",
        "Great quality, fast delivery!",
    ]
    for s in samples:
        print(json.dumps(analyze_review(s), ensure_ascii=False, indent=2))