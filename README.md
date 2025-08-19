**📡 Projet Data Engineering -- Détection de Harcèlement sur Reddit,
Twitter et Telegram**

Ce projet implémente une pipeline complète de **collecte**,
**prétraitement**, **analyse de sentiment** et **stockage** de contenus
issus de Reddit, Twitter et Telegram, dans le but de détecter des cas
potentiels de **harcèlement en ligne**.

**🗂️ Structure du projet**



.

├── scraper.py

├── preprocessing.py

├── ingest.py

├── nlp_pipeline.py

├──.env

└── README.md

**🛰️ Étape 1 -- Scraping des données (scraper.py)**

**🔸 Reddit**

-   Utilisation de la la bibliothèque praw

-   Recherche dans les sous-reddits : Buluying,confession, harcelement,
    etc.

-   Stocke les posts dans MongoDB

**🔸 Twitter**

-   Utilisation tweepy et requests avec l'API v2

-   Recherche de tweets avec mots-clés : harcèlement, violence,
    cyberbullying, etc.

-   🔒 **Remarque :** Lors du scraping, **Twitter a temporairement
    bloqué plusieurs fois les requêtes API** en raison des limitations
    de taux (rate limits)

**🔸 Telegram**

-   Utilisation Telethon

-   Scraper a partir des canaux publics comme : \"CybercrimeInfo\",
    \"CPH_bullying\", \"popy234\",  \"worldofviolence\", \"violencezs\"

-   Extraire les messages publics

📌 **Toutes les données sont stockées dans MongoDB dans une collection
brute posts** avec le format :

{

\"source\": \"reddit\",

\"contenu\": \"Je suis harcelé au travail\...\",

\"url\": \"\...\",

\"date\": \"\...\",

\"auteur\": \"\...\"

}

**🧹 Étape 2 -- Prétraitement du texte**

Après la phase de scraping, les messages collectés depuis Reddit,
Twitter et Telegram doivent être nettoyés et normalisés pour permettre
une analyse NLP efficace (notamment l'analyse de sentiment et la
détection de harcèlement).

Cette étape est réalisée via un script Python preprocessing.py. Elle
comprend plusieurs sous-étapes détaillées ci-dessous.

**📚 Bibliothèques utilisées**

-   **re** : pour le nettoyage via expressions régulières

-   **emoji** : pour la suppression des emojis

-   **nltk** : pour la tokenisation et la suppression des stopwords

-   **spacy** : pour la lemmatisation des mots

-   **langdetect** : pour la détection automatique de la langue

-   **deep_translator** : pour la traduction automatique des textes

-   **langcodes** : pour standardiser les codes de langue

**🔄 Pipeline de nettoyage**

**1. Suppression des éléments parasites**

Le texte brut peut contenir de nombreux éléments inutiles comme :

-   Les balises HTML

-   Les emojis

-   Les URLs

-   Les mentions (@user)

-   Les caractères spéciaux

Ces éléments sont supprimés pour conserver uniquement le contenu textuel
pertinent.

**2. Mise en forme standard**

-   Conversion de tout le texte en minuscules

-   Nettoyage des caractères spéciaux ou répétitifs

Cela garantit une cohérence dans le traitement linguistique.

**3. Détection de la langue**

Chaque texte est soumis à une détection automatique de la langue
(français, arabe, anglais, etc.) grâce à des bibliothèques spécialisées.

**4. Traduction automatique**

Pour normaliser l'analyse, tous les textes non-anglophones sont traduits
automatiquement vers l'anglais à l'aide de traducteurs automatiques.
Cela permet un traitement unifié pour les modèles NLP.

**5. Suppression des stopwords**

Les mots vides (ex. : \"le\", \"de\", \"et\", etc.) sont retirés car ils
n\'apportent pas de valeur sémantique dans le cadre d\'une
classification ou d\'une analyse.

**6. Lemmatisation**

Chaque mot est ramené à sa forme racine ou canonique (ex. : \"menacé\",
\"menaceront\" deviennent \"menacer\"). Cela permet de réduire la
complexité du vocabulaire et d\'améliorer la cohérence des textes
traités.

**🧠 Objectif de cette étape**

Ce pipeline permet d'obtenir un **texte propre, unifié, et prêt pour les
étapes suivantes de NLP**, telles que l'analyse de sentiment,ou
l'indexation dans Elasticsearch.

Chaque message traité possède désormais :

-   Une **langue identifiée**

-   Une **version nettoyée et traduite du texte**

-   Une **version lemmatisée sans stopwords**

**🧠 Étape 3 -- Analyse de sentiment & enrichissement NLP**

**🔎 Objectif**

Dans cette phase, chaque message collecté est enrichi avec des
informations supplémentaires grâce à un **pipeline NLP**. Ce pipeline
permet de :

-   Nettoyer le texte (via preprocessing.py)

-   Identifier la langue du message

-   Traduire automatiquement en anglais si nécessaire

-   Analyser le **sentiment** du texte

-   Mettre à jour MongoDB avec les nouvelles métadonnées

**🧩 Fichier concerné**

Le script principal s'appelle nlp_pipeline.py. Il repose sur des
bibliothèques robustes comme transformers, langdetect, langcodes,
pymongo et des variables d'environnement sécurisées (.env).

**🔧 Fonctionnement détaillé**

**1. Connexion à la base de données MongoDB**

La première étape consiste à récupérer tous les documents depuis une
collection MongoDB. L'accès se fait grâce aux paramètres stockés dans le
fichier .env :

-   MONGO_URI

-   MONGO_DB

-   MONGO_COLLECTION

Chaque document contient à minima un champ \"contenu\" représentant le
message brut.

**2. Nettoyage du texte**

Chaque message est nettoyé grâce à la fonction nettoyer_contenu()
importée depuis preprocessing.py. Cette fonction applique un ensemble de
transformations :

-   Suppression des HTML, emojis, URLs, mentions

-   Mise en minuscules

-   Détection et traduction automatique en anglais

-   Suppression des stopwords

-   Lemmatisation

**3. Détection automatique de la langue**

La langue du texte est détectée automatiquement à l'aide de la
bibliothèque langdetect, puis convertie en nom clair (ex. : fr →
Français) via langcodes.

**4. Analyse de sentiment**

L'analyse de sentiment repose sur un modèle pré-entraîné de Hugging Face
:\
👉 **cardiffnlp/twitter-roberta-base-sentiment**

Ce modèle attribue un label à chaque texte :

-   **LABEL_0** → négatif

-   **LABEL_1** → neutre

-   **LABEL_2** → positif

Les prédictions sont traduites en valeurs claires (positif, négatif,
neutre) grâce à un dictionnaire de correspondance.

**5. Enrichissement des documents**

Chaque document est enrichi avec trois nouveaux champs :

{

\"texte_nettoye_traduit\": \"\...\",

\"langue\": \"Français\",

\"sentiment\": \"négatif\"

}

**6. Mise à jour dans MongoDB**

Les documents enrichis sont ensuite réécrits dans MongoDB via une mise à
jour par URL. Seuls les champs texte_nettoye_traduit, langue et
sentiment sont ajoutés ou mis à jour.

**✅ Résultat**

Chaque message collecté est désormais :

-   Nettoyé

-   Uniformisé en anglais

-   Annoté avec la **langue d'origine**

-   Étiqueté avec un **sentiment** clair

-   Stocké dans MongoDB de manière enrichie

**🧰 Bibliothèques utilisées**

-   **Scraping** : praw, tweepy, telethon

-   **NLP** : nltk, spacy, langdetect, langcodes, deep_translator

-   **Sentiment Analysis** : Transformers (modèle RoBERTa)

-   **MongoDB** : pymongo

**🗂️ Étape 4 -- Indexation dans Elasticsearch**

**🎯 Objectif**

Après avoir enrichi les messages collectés avec des informations NLP,
cette étape vise à **indexer ces documents dans Elasticsearch** afin de
permettre des recherches, analyses et visualisations avancées à l'aide
de Kibana ou d\'autres outils.

**🔌 Connexions**

-   **MongoDB** : les documents enrichis sont extraits depuis la
    collection définie dans le fichier .env.

-   **Elasticsearch** : la connexion se fait via l\'API Python
    elasticsearch-py, avec authentification de base (login/mot de passe)
    et désactivation de la vérification SSL si nécessaire.

> **🏗️ Création de l'index Elasticsearch**

Un index nommé harcelement_posts est créé si celui-ci n'existe pas
encore. Cet index contiendra tous les messages enrichis avec les champs
nécessaires à l'analyse.

**🔄 Transfert des données (ETL)**

L'objectif est de **migrer les documents enrichis** de MongoDB vers
Elasticsearch. Cela se fait en plusieurs sous-étapes :

1.  **Lecture de MongoDB** : chaque document est parcouru un par un.

2.  **Transformation** : pour chaque document, seuls les champs utiles
    sont extraits :

    -   titre

    -   contenu

    -   auteur

    -   date

    -   URL

    -   langue

    -   sentiment (négatif, neutre, positif : issue de l'étape NLP)

3.  **Indexation en bulk** : tous les documents sont ensuite envoyés
    **par lots** vers Elasticsearch à l'aide de la méthode bulk() du
    module elasticsearch.helpers.

> **✅ Résultat**
>
> Une fois l'indexation terminée :

-   Tous les messages sont **consultables via Elasticsearch**

-   L'analyse de sentiment et les métadonnées sont **recherchables et
    filtrables**

-   L'index harcelement_posts est prêt à être **connecté à Kibana** pour
    visualisation et détection de tendances

**📊 Étape 5 -- Visualisation avec Kibana**

**🎯 Objectif**

L'objectif de cette étape est de **créer un tableau de bord interactif
dans Kibana** pour explorer les données indexées dans Elasticsearch.
Cela permet de **mieux comprendre les dynamiques du harcèlement en
ligne** à travers les plateformes analysées (Reddit, Twitter, Telegram).

**🔍 Connexion à Kibana**

-   Lancement de Kibana via l'interface web (par défaut :
    http://localhost:5601)

-   Vérification que l'index harcelement_posts est bien détecté

-   Création d'un index pattern Kibana associé à l'index Elasticsearch
    (harcelement_posts)

**🧱 Création du tableau de bord** Une fois l'index configuré, un
**dashboard Kibana** est construit avec les visualisations suivantes :

**📌 Visualisation 1 : Répartition des langues**

-   **Type** : Diagramme circulaire (Pie chart) ou histogramme
    horizontal

-   **Champ utilisé** : langue

-   **But** : Identifier les langues les plus représentées dans les
    messages collectés

**📌 Visualisation 2 : Répartition des sentiments**

-   **Type** : pie chart

-   **Champ utilisé** : sentiment

-   **But** : Comprendre la tonalité globale des messages (positif,
    neutre, négatif)

**📌 Visualisation 3 : Évolution temporelle des publications**

-   **Type** : Courbe de temps (Time series / Line chart)

-   **Champ utilisé** : date

-   **But** : Analyser les pics d\'activité et les périodes où les cas
    de harcèlement sont les plus fréquents

**📌 Visualisation 4 : Liste des contenus les plus négatifs**

-   **Type** : Tableau (Data Table)

-   **Champs utilisés** : contenu, auteur, date, sentiment

-   **Filtre appliqué** : sentiment = negatif

-   **But** : Permet de consulter rapidement les publications les plus
    préoccupantes

**✅ Résultat**

À la fin de cette étape, tu obtiens un tableau de bord Kibana complet et
dynamique permettant de :

-   **Surveiller les tendances** linguistiques et émotionnelles

-   **Identifier rapidement** les messages à risque

-   **Appuyer visuellement une analyse qualitative ou statistique**

**✅ Conclusion Générale**

Ce projet fournit une **solution complète d\'ingestion, de traitement,
d\'analyse et de visualisation de contenus liés au harcèlement en
ligne**, collectés depuis plusieurs plateformes sociales (Reddit,
Twitter, Telegram).

Grâce à une **pipeline automatisée et modulaire**, les données brutes
sont :

1.  **Collectées** via des scripts de scraping adaptés à chaque source,

2.  **Nettoyées et enrichies** par un traitement NLP incluant la
    détection de langue, la traduction automatique, et l'analyse de
    sentiment via des modèles Transformers,

3.  **Indexées efficacement** dans une base de données Elasticsearch,

4.  **Explorées visuellement** à travers des tableaux de bord Kibana
    dynamiques.

L'ensemble offre une base solide pour :

-   **Surveiller les tendances de harcèlement en ligne** en temps réel,

-   **Identifier les messages négatifs ou préoccupants**,

-   **Appuyer des initiatives de prévention**, de recherche ou de
    modération automatisée.
