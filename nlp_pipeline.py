# nlp_pipeline.py
from transformers import pipeline, AutoTokenizer
from langdetect import detect
from typing import List, Dict
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import langcodes
from preprocessing import nettoyer_contenu
from ingest import run_ingest

# 🌍 Variables d’environnement
load_dotenv()
run_ingest()

# 🔌 Connexion MongoDB
def init_mongo_collection() -> MongoClient:
    mongo_uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB")
    coll_name = os.getenv("MONGO_COLLECTION")
    client = MongoClient(mongo_uri)
    return client[db_name][coll_name]

# 🤖 Pipeline de sentiment
sentiment_model = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment")
tokenizer = AutoTokenizer.from_pretrained("cardiffnlp/twitter-roberta-base-sentiment")
MAX_TOKENS = 512

# 🏷️ Mapping CardiffNLP
LABEL_MAPPING = {
    "LABEL_0": "negatif",
    "LABEL_1": "neutre",
    "LABEL_2": "positif"
}

# 😊 Analyse de sentiment
def detect_sentiment(text: str) -> str:
    try:
        inputs = tokenizer(text, truncation=True, max_length=MAX_TOKENS, return_tensors="pt")
        outputs = sentiment_model.model(**inputs)
        scores = outputs[0].detach().softmax(dim=1).squeeze()
        label_id = scores.argmax().item()
        label = sentiment_model.model.config.id2label[label_id]
        return LABEL_MAPPING.get(label, "indéfini")
    except Exception as e:
        print(f"⚠️ Erreur analyse sentiment : {e}")
        return "indéfini"

# 🔁 Traitement + injection dans MongoDB au fil de l'eau
def enrich_and_update(collection, documents: List[Dict]):
    updated = 0

    for doc in documents:
        url = doc.get("url")
        contenu_brut = doc.get("contenu", "")

        if not url or not contenu_brut.strip():
            continue

        texte_nettoye = nettoyer_contenu(contenu_brut)
        if not texte_nettoye:
            continue

        try:
            langue_code = detect(texte_nettoye)
            langue_nom = langcodes.get(langue_code).language_name().capitalize()
        except:
            langue_nom = "Unknown"

        sentiment = detect_sentiment(texte_nettoye)

        # Mise à jour MongoDB immédiate
        update = {
            "$set": {
                "texte_nettoye_traduit": texte_nettoye,
                "langue": langue_nom,

                "sentiment": sentiment
            }
        }
        result = collection.update_one({"url": url}, update)
        if result.modified_count > 0:
            updated += 1
            print(f"✅ MAJ : {url} → [{langue_nom}] / {sentiment}")

    print(f"\n📌 {updated} document(s) enrichi(s) et mis à jour dans MongoDB.")

# 🚀 Pipeline
if __name__ == "__main__":
    collection = init_mongo_collection()
    raw_docs = list(collection.find({}))
    print(f"📦 {len(raw_docs)} documents bruts chargés depuis MongoDB.\n")
    enrich_and_update(collection, raw_docs)

