import pandas as pd
from analyzer import analyze_batch

df = pd.read_csv("data/test_samples.csv", encoding="utf-8")
results = analyze_batch(df["text"].tolist())

df["predicted"] = [r["sentiment"] for r in results]
df["confidence"] = [r["confidence"] for r in results]
df["correct"] = df["sentiment"] == df["predicted"]

print(f"\nÜmumi accuracy: {df['correct'].mean():.0%} "
      f"({df['correct'].sum()}/{len(df)})\n")

print("Tip üzrə accuracy:")
print(df.groupby("type")["correct"].mean().apply(lambda x: f"{x:.0%}"))

print("\nSəhv tapılanlar:")
print(df[~df["correct"]][["text", "sentiment", "predicted", "confidence"]]
      .to_string(index=False))

flagged = df["confidence"] < 0.60
errors = ~df["correct"]
print(f"\nSəhvlərin {(errors & flagged).sum()}/{errors.sum()}-i needs_review ilə tutuldu")
print(f"Doğru cavablardan {(~errors & flagged).sum()}-i artıq yoxlama üçün işarələndi")

df.to_csv("data/evaluation_results.csv", index=False, encoding="utf-8-sig")