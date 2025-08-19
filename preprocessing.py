import re
from typing import List
from bs4 import BeautifulSoup
from langdetect import detect
from deep_translator import GoogleTranslator
import nltk
import spacy
from nltk.corpus import stopwords as nltk_stopwords

# Téléchargement des ressources
nltk.download('stopwords')
stop_words_en = set(nltk_stopwords.words('english'))
nlp = spacy.load("en_core_web_sm")

# Nettoyage brut du texte
def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = BeautifulSoup(text, "html.parser").get_text()  # HTML
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)          # URLs
    text = re.sub(r"@\w+|#\w+", " ", text)                # Mentions & hashtags

    # Emojis & symboles Unicode
    emoji_pattern = re.compile(
        "[" +
        u"\U0001F600-\U0001F64F" +
        u"\U0001F300-\U0001F5FF" +
        u"\U0001F680-\U0001F6FF" +
        u"\U0001F1E0-\U0001F1FF" +
        u"\U00002700-\U000027BF" +
        u"\U0001F900-\U0001F9FF" +
        u"\U00002600-\U000026FF" +
        "]+", flags=re.UNICODE)
    text = emoji_pattern.sub(r" ", text)

    text = re.sub(r"[^\w\s]", " ", text)   # ponctuation
    text = re.sub(r"\d+", " ", text)       # chiffres
    text = re.sub(r"\s+", " ", text).strip()

    return text

# Traduction automatique → anglais
def translate_to_english(text: str) -> str:
    try:
        if len(text) <= 5000:
            return GoogleTranslator(source='auto', target='en').translate(text)
        else:
            print(f"Texte > 5000 caractères ignoré.")
            return ""
    except Exception as e:
        print(f"Erreur traduction : {e}")
        return ""

# Stopwords anglais
def remove_stopwords(text: str) -> str:
    return " ".join([word for word in text.split() if word not in stop_words_en])

# Lemmatisation anglaise
def lemmatize(text: str) -> str:
    doc = nlp(text)
    return " ".join([token.lemma_ for token in doc if not token.is_punct and not token.is_space])

#  Pipeline complet sur un contenu
def nettoyer_contenu(contenu: str) -> str:
    """
    Nettoie un champ 'contenu' brut :
    - nettoyage
    - traduction anglaise (si nécessaire et court)
    - suppression stopwords
    - lemmatisation
    Retourne : texte final propre en anglais
    """
    if not isinstance(contenu, str) or not contenu.strip():
        return ""

    # Nettoyage de base
    texte = clean_text(contenu)
    if not texte:
        return ""

    # Langue
    try:
        lang = detect(texte)
    except:
        lang = "unknown"

    # Traduction si ≠ anglais et < 5000
    if lang != "en":
        if len(texte) > 5000:
            return ""
        texte = translate_to_english(texte)
        if not texte:
            return ""

    # Final : stopwords + lemmatisation
    texte = remove_stopwords(texte)
    texte = lemmatize(texte)

    return texte
