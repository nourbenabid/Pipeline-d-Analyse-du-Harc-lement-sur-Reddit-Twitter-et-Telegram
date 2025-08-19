# ingest.py
import os
from dotenv import load_dotenv
from typing import List, Dict
from pymongo import MongoClient, errors, collection
import ssl
import certifi
import os
from scraper import scrap_telegram_messages, scrap_twitter, scrap_reddit, init_reddit
# from scraper import scrap_twitter_twint


os.environ['SSL_CERT_FILE'] = certifi.where()

load_dotenv()
print(os.getenv("MONGO_COLLECTION"))
def init_mongo_collection() -> collection.Collection:
    """Initialise la connexion MongoDB et retourne la collection cible.

    Returns:
        La collection MongoDB dans laquelle insérer les données.
    """
    mongo_uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB")
    coll_name = os.getenv("MONGO_COLLECTION")

    client = MongoClient(mongo_uri)
    db = client[db_name]

    if coll_name not in db.list_collection_names():
        db.create_collection(coll_name)
        print(f"✅ Collection '{coll_name}' créée.")
    else:
        print(f"📁 Collection '{coll_name}' déjà existante.")

    coll = db[coll_name]
    coll.create_index("url", unique=True)  # éviter les doublons
    return coll

def insert_posts(collection: collection.Collection, posts: List[Dict]) -> int:
    """Insère les posts dans MongoDB en évitant les doublons.

    Args:
        collection: La collection MongoDB cible.
        posts: Liste des documents à insérer.

    Returns:
        Le nombre de documents réellement insérés.
    """
    inserted = 0
    for post in posts:
        try:
            collection.insert_one(post)
            inserted += 1
        except errors.DuplicateKeyError:
            continue
    return inserted

def run_ingest() -> None:
    """Exécute le pipeline d’ingestion Reddit et Telegram."""
    reddit = init_reddit()
    coll = init_mongo_collection()

    # ---- Reddit ----
    subreddits = [
        "cyberbullying",
        "bullying",
        "TrueOffMyChest",
        "raisedbynarcissists",
        "emotionalabuse",
        "traumatoolbox",
        "StopBullying", 
        "menace"
    ]

    for subreddit in subreddits:
        print(f"\n🔍 Scraping Reddit → r/{subreddit}")
        posts = scrap_reddit(reddit, subreddit)
        count = insert_posts(coll, posts)
        print(f"✅ {count} posts insérés depuis r/{subreddit}")
    
        #     # ----------- Twitter ----------
    queries = [
        "cyberbullying",
        "bullying",
        "TrueOffMyChest",
        "raisedbynarcissists",
        "emotionalabuse",
        "traumatoolbox",
        "StopBullying", 
        'menace',     "harcèlement",
    "violence scolaire",
    "cyberharcèlement",
    "intimidation"
    ]
    for query in queries:
        print(f"\n🔍 Scraping Twitter → '{query}'")
        tweets = scrap_twitter(query, max_results=50)
        count = insert_posts(coll, tweets)
        print(f"✅ {count} tweets insérés pour '{query}'")

    # ---- Telegram ----
    channels = [
        "CybercrimeInfo",
        "CPH_bullying",
        "popy234", 
        "worldofviolence",
        "violencezs"
    ]

    for channel in channels:
        print(f"\n🔍 Scraping Telegram → @{channel}")
        posts = scrap_telegram_messages(channel)
        count = insert_posts(coll, posts)
        print(f"✅ {count} messages insérés depuis Telegram @{channel}")
