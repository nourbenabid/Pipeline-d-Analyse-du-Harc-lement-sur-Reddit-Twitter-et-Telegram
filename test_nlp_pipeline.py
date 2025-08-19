import unittest
from unittest.mock import patch, MagicMock
from nlp_pipeline import enrich_and_update, detect_sentiment


class TestNLPPipeline(unittest.TestCase):

    def test_detect_sentiment_basic(self):
        # Cas simples, sans mocking
        self.assertEqual(detect_sentiment("I love this!"), "positif")
        self.assertEqual(detect_sentiment("This is terrible."), "negatif")
        self.assertEqual(detect_sentiment("Certain remarks are made frequently by one user toward another."), "neutre")

    @patch("nlp_pipeline.detect_sentiment", return_value="positif")
    @patch("nlp_pipeline.nettoyer_contenu", return_value="cleaned english content")
    @patch("nlp_pipeline.detect", return_value="en")
    @patch("nlp_pipeline.langcodes.get")
    def test_enrich_and_update_document_successful(
        self, mock_lang_get, mock_detect, mock_clean, mock_sentiment
    ):
        # Setup du mock pour langcodes.get("en").language_name() → "English"
        mock_lang_get.return_value.language_name.return_value = "English"

        # Mock MongoDB collection
        mock_collection = MagicMock()
        mock_collection.update_one.return_value.modified_count = 1

        documents = [{
            "url": "https://example.com/post/1",
            "contenu": "Texte à nettoyer et traduire"
        }]

        enrich_and_update(mock_collection, documents)

        mock_collection.update_one.assert_called_once()
        call_args = mock_collection.update_one.call_args[0]
        update = call_args[1]["$set"]

        self.assertEqual(update["langue"], "English")
        self.assertEqual(update["sentiment"], "positif")
        self.assertEqual(update["texte_nettoye_traduit"], "cleaned english content")

    def test_enrich_and_update_skips_invalid(self):
        mock_collection = MagicMock()
        docs = [{"url": "", "contenu": ""}]  # invalide
        enrich_and_update(mock_collection, docs)
        mock_collection.update_one.assert_not_called()


if __name__ == "__main__":
    print("✅ Lancement des tests NLP pipeline...\n")
    unittest.main(verbosity=2)
