import unittest

from generator import generate, is_valid


class GeneratorTests(unittest.TestCase):
    def test_every_style(self):
        for style in ("guide", "listicle", "comparison"):
            result = generate("Cyber Security", style=style, use_ai=False)
            self.assertEqual(len(result["titles"]), 3)
            self.assertEqual(result["sections"][0]["heading"], "Introduction")
            self.assertEqual(result["sections"][-1]["heading"], "Conclusion")
            self.assertTrue(is_valid(result))

    def test_empty_topic(self):
        with self.assertRaises(ValueError):
            generate("   ", use_ai=False)

    def test_unknown_style(self):
        with self.assertRaises(ValueError):
            generate("AI", style="poem", use_ai=False)

    def test_bad_model_output(self):
        self.assertFalse(is_valid({"titles": [], "sections": []}))


if __name__ == "__main__":
    unittest.main()
