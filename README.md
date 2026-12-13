# Smart Feedback Analyzer

Müştəri rəylərinin tonunu (positive / neutral / negative) və mövzusunu (qiymət, xidmət, keyfiyyət, çatdırılma) müəyyən edən alət. Azərbaycan və ingilis dillərini dəstəkləyir.

## Funksiyalar
- Tək rəy analizi (ton, mövzu, confidence)
- Toplu analiz (CSV və ya siyahı)
- Ümumi statistika və qrafiklər
- JSON çıxışı
- Aşağı confidence olan rəylərin "yoxlanmalıdır" kimi işarələnməsi

## Quraşdırma və işə salma
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Brauzerdə `localhost:8501` açılır. İlk işə salmada model (~1 GB) internetdən yüklənir.

CSV-də rəylər `text` adlı sütunda olmalıdır. API açarı tələb olunmur.

## Model seçimi və səbəbi
**Ton:** `cardiffnlp/twitter-xlm-roberta-base-sentiment` (Hugging Face). Çoxdilli modeldir, hazır Positive/Neutral/Negative etiketi və confidence verir, API açarı və pul tələb etmir, kompüterdə lokal işləyir.

**Mövzu:** Azərbaycan və ingilis açar sözləri ilə qayda əsaslı yanaşma. Sadədir, izah etmək asandır və nəticəni yoxlamaq mümkündür.

**Alternativlər:** LLM API (Claude, Gemini) sarkazmı daha yaxşı tuta bilər, amma açar və xərc tələb edir. Məqsəd mürəkkəb model yox, yoxlanılmış nəticə olduğu üçün lokal modeli seçdim.

## Nəticənin yoxlanılması
20 əl ilə etiketlənmiş test rəyi (`data/test_samples.csv`), 3 tip: normal (15), qarışıq (2), sarkazm (3). İşə salmaq: `python evaluate.py`

| Tip | Düzgün | Accuracy |
|---|---|---|
| Normal | 14/15 | 93% |
| Qarışıq | 1/2 | 50% |
| Sarkazm | 1/3 | 33% |
| **Ümumi** | **16/20** | **80%** |

Səhv tapılan 4 rəydən 3-ü confidence < 0.60 olduğu üçün `needs_review` ilə tutuldu.

## Düşünmə hissəsi: sarkazm
Model sarkastik rəylərdə səhv edir (məsələn, "Əla, sifarişim cəmi 3 həftəyə gəldi." rəyini positive saydı). Bunu belə idarə edirəm:
- Aşağı confidence (< 0.60) olan rəylər `needs_review: true` ilə işarələnir və interfeysdə xəbərdarlıq çıxır. Qarışıq və sarkastik rəylərin çoxu bu yolla tutulur.
- Bu, tam həll deyil: "Çox sürətli xidmət, 2 saat gözlədim." rəyi 0.71 confidence ilə səhv təsnif olundu. Test setində 5 düzgün cavab da lazımsız yerə işarələndi.
- Gələcək yaxşılaşdırma: sarkazm üçün LLM ilə ikinci yoxlama, azərbaycanca sarkazm nümunələri ilə fine-tuning, daha böyük test seti.

## Məhdudiyyətlər
- Test seti kiçikdir (20 nümunə), accuracy təxmini göstəricidir.
- Mövzu aşkarlanması açar sözlərə əsaslanır, lüğətdə olmayan ifadələri tutmur.
- Model yüksək əminliklə də səhv edə bilər.

## Fayl strukturu
```
app.py          Streamlit interfeysi
analyzer.py     ton və mövzu analizi
evaluate.py     test setində accuracy
data/           test nümunələri və nəticələr
```
## Demo
![Tək rəy](screenshots/single.png)
![Toplu analiz](screenshots/batch.png)