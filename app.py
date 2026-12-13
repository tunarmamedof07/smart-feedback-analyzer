import json
from collections import Counter

import pandas as pd
import streamlit as st

from analyzer import analyze_review, analyze_batch

st.set_page_config(page_title="Smart Feedback Analyzer", page_icon="💬")
st.title("Smart Feedback Analyzer")
st.caption("Müştəri rəylərinin tonunu və mövzusunu müəyyən edən AI aləti")


def show_stats(results):
    df = pd.DataFrame(results)
    total = len(df)
    counts = df["sentiment"].value_counts()

    cols = st.columns(3)
    for col, label in zip(cols, ["positive", "neutral", "negative"]):
        n = int(counts.get(label, 0))
        col.metric(label.capitalize(), f"{n / total:.0%}")
        col.caption(f"{n} rəy")

    topics = Counter(t for ts in df["topics"] for t in ts)
    if topics:
        top, n = topics.most_common(1)[0]
        st.write(f"Analiz edilən rəy sayı: **{total}** · "
                 f"Ən çox qeyd olunan mövzu: **{top}** ({n})")
        st.subheader("Mövzular")
        st.bar_chart(pd.Series(topics))
    else:
        st.write(f"Analiz edilən rəy sayı: **{total}**")

    st.subheader("Ton paylanması")
    st.bar_chart(counts)

    flagged = int(df["needs_review"].sum())
    if flagged:
        st.warning(f"{flagged} rəyin confidence səviyyəsi aşağıdır, əl ilə yoxlanmalıdır.")

    table = df.copy()
    table["topics"] = table["topics"].apply(", ".join)
    st.dataframe(table, use_container_width=True)

    st.download_button(
        "JSON yüklə",
        json.dumps(results, ensure_ascii=False, indent=2),
        file_name="results.json",
        mime="application/json",
    )


tab1, tab2 = st.tabs(["Tək rəy", "Toplu analiz"])

with tab1:
    text = st.text_area("Rəy mətni", placeholder="Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir.")
    if st.button("Analyze"):
        if text.strip():
            with st.spinner("Analiz edilir..."):
                res = analyze_review(text)
            st.write(f"**Ton:** {res['sentiment'].upper()}")
            st.write(f"**Mövzu:** {', '.join(res['topics']) or 'tapılmadı'}")
            st.write(f"**Etibarlılıq:** {res['confidence']}")
            if res["needs_review"]:
                st.warning("Model əmin deyil, nəticə əl ilə yoxlanmalıdır.")
            st.json(res)
        else:
            st.error("Rəy mətni daxil edin.")

with tab2:
    file = st.file_uploader("CSV yüklə (sütun adı: text)", type="csv")
    pasted = st.text_area("və ya hər sətrə bir rəy yaz", height=150)
    if st.button("Toplu analiz et"):
        texts = []
        if file is not None:
            df_in = pd.read_csv(file)
            if "text" in df_in.columns:
                texts = df_in["text"].dropna().astype(str).tolist()
            else:
                st.error("CSV-də 'text' sütunu olmalıdır.")
        elif pasted.strip():
            texts = [line for line in pasted.splitlines() if line.strip()]

        if texts:
            with st.spinner(f"{len(texts)} rəy analiz edilir..."):
                results = analyze_batch(texts)
            show_stats(results)