from transformers import pipeline

clf = pipeline("sentiment-analysis",
               model="cardiffnlp/twitter-xlm-roberta-base-sentiment")

print(clf("Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir."))