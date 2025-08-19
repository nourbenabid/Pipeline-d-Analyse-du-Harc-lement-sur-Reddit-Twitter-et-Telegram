# reddit_scraper.py
import praw
import os
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Dict
import snscrape.modules.twitter as sntwitter
from typing import List, Dict
from telethon.sync import TelegramClient
from telethon.tl.functions.messages import GetHistoryRequest
from typing import List, Dict
import ssl
import certifi
from dotenv import load_dotenv
import os
from pathlib import Path
import requests

load_dotenv()
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

def init_reddit() -> praw.Reddit:
    """Initialise la connexion à l'API Reddit via PRAW."""
    reddit = praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent=os.getenv("REDDIT_USER_AGENT")
    )
    return reddit

def scrap_reddit(reddit: praw.Reddit, subreddit_name: str) -> List[Dict]:
    """Scrape tous les posts disponibles d'un subreddit donné (sans limite explicite).

    Args:
        reddit: Objet Reddit initialisé.
        subreddit_name: Nom du subreddit à scraper.

    Returns:
        Une liste de dictionnaires contenant les données des posts.
    """
    posts: List[Dict] = []
    subreddit = reddit.subreddit(subreddit_name)

    for post in subreddit.hot(limit=None):  # ⬅️ plus de limite
        if not post.selftext.strip():
            continue

        post_data = {
            "titre": post.title,
            "contenu": post.selftext,
            "auteur": str(post.author),
            "date": datetime.utcfromtimestamp(post.created_utc),
            "url": post.url,
            "source": "reddit"
        }
        posts.append(post_data)

    return posts

def scrap_twitter(query: str, max_results: int = 10) -> List[Dict]:
    bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
    search_url = "https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {bearer_token}"}
    params = {
        "query": query,
        "max_results": max_results,
        "tweet.fields": "author_id,created_at,text"
    }

    tweets = []

    response = requests.get(search_url, headers=headers, params=params)
    if response.status_code == 200:
        for tweet in response.json().get("data", []):
            tweets.append({
                "titre": tweet["text"][:100] + "..." if len(tweet["text"]) > 100 else tweet["text"],
                "contenu": tweet["text"],
                "auteur": tweet["author_id"],
                "date": tweet["created_at"],
                "url": f"https://twitter.com/i/web/status/{tweet['id']}",
                "source": "twitter"
            })
    elif response.status_code == 429:
        print(f"⚠️ Limite atteinte pour '{query}' – aucun tweet récupéré.")
    else:
        print(f"❌ Erreur Twitter {response.status_code} pour '{query}' : {response.text}")

    return tweets

def scrap_telegram_messages(channel_username: str) -> List[Dict]:
    """Scrape tous les messages disponibles d’un canal Telegram public (sans limite fixée)."""
    api_id = int(os.getenv("TELEGRAM_API_ID"))
    api_hash = os.getenv("TELEGRAM_API_HASH")

    messages: List[Dict] = []

    with TelegramClient("anon", api_id, api_hash) as client:
        entity = client.get_entity(channel_username)

        offset_id = 0
        while True:
            history = client(GetHistoryRequest(
                peer=entity,
                limit=100,  # Telegram n'autorise que 100 messages par page
                offset_id=offset_id,
                offset_date=None,
                max_id=0,
                min_id=0,
                add_offset=0,
                hash=0
            ))

            if not history.messages:
                break

            for msg in history.messages:
                if not msg.message:
                    continue
                messages.append({
                    "titre": msg.message[:100] + "..." if len(msg.message) > 100 else msg.message,
                    "contenu": msg.message,
                    "auteur": str(msg.from_id.user_id) if msg.from_id else "inconnu",
                    "date": msg.date.isoformat(),
                    "url": f"https://t.me/{channel_username}/{msg.id}",
                    "source": "telegram"
                })

            offset_id = history.messages[-1].id  # continue à partir du dernier message

    return messages
