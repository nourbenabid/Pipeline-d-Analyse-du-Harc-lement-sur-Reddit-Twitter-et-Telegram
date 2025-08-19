import unittest
from unittest.mock import patch
from preprocessing import clean_text, translate_to_english, remove_stopwords, lemmatize, nettoyer_contenu

class TestPreprocessing(unittest.TestCase):

    def test_clean_text(self):
        raw = "<p>Hello 😊 http://example.com</p> #test @user123 2023!"
        cleaned = clean_text(raw)
        self.assertIn("hello", cleaned)
        self.assertNotIn("http", cleaned)
        self.assertNotIn("#", cleaned)
        self.assertNotIn("@", cleaned)
        self.assertNotIn("2023", cleaned)

    @patch("preprocessing.GoogleTranslator.translate", return_value="hello world")
    def test_translate_to_english(self, mock_translate):
        fr_text = "bonjour le monde"
        translated = translate_to_english(fr_text)
        self.assertEqual(translated, "hello world")
        mock_translate.assert_called_once()

    def test_remove_stopwords(self):
        text = "this is a test sentence with some stopwords"
        result = remove_stopwords(text)
        self.assertNotIn("is", result)
        self.assertNotIn("a", result)

    def test_lemmatize(self):
        text = "running walked cats"
        result = lemmatize(text)
        # Les lemmes dépendent du modèle utilisé
        self.assertIn("run", result)
        self.assertIn("walk", result)
        self.assertIn("cat", result)

    @patch("preprocessing.GoogleTranslator.translate", return_value="hello world this test")
    def test_nettoyer_contenu(self, mock_translate):
        raw = "Bonjour à tous 😊 http://site.com !"
        cleaned = nettoyer_contenu(raw)
        self.assertIsInstance(cleaned, str)
        self.assertNotIn("bonjour", cleaned.lower())  # le texte est censé être traduit
        self.assertIn("test", nettoyer_contenu("ceci est un test"))

if __name__ == '__main__':
    unittest.main()
