import unittest
from recipe_app import get_recipe_scraper  # first self-made successful import. Woohoo!

class TestRecipeScraper(unittest.TestCase):
    
    # Links extracted from recipe_links.md in scratch directory. Each of these recipes is derived from a different website, highlighting the flexibility of the program. 
    # Additional recipe urls can be added for further testing.
    test_urls = [
        "https://www.spendwithpennies.com/easy-bread-pudding/",
        "https://www.seriouseats.com/peppermint-mocha-11842590",
        "https://www.recipetineats.com/chicken-cordon-bleu-easy-fancy/",
        "https://natashaskitchen.com/apple-pie-recipe/",
        "https://www.loveandlemons.com/broccoli-cheddar-soup/",
        "https://sallysbakingaddiction.com/nutella-cream-pie/"
    ]

    def test_fetch_and_parse_recipes(self):
        """
        Iterates through the list of URLs and verifies that the scraper
        can successfully retrieve the title, ingredients, and instructions.
        """
        print(f"\n=== STARTING RECIPE SCRAPING TESTS ON {len(self.test_urls)} RECIPES ===\n")

        for url in self.test_urls:  # Iterates through list of urls in test_urls
            with self.subTest(url=url):
                print(f"Testing: {url} ...", end=" ")
                
                try:
                    # 1. Attempts to scrape using the logic from the main app
                    scraper = get_recipe_scraper(url)
                    
                    # 2. Asserts Title exists
                    title = scraper.title()
                    self.assertIsNotNone(title, "Title should not be None")
                    self.assertNotEqual(title, "", "Title should not be empty")

                    # 3. Asserts Ingredients exist
                    ingredients = scraper.ingredients()
                    self.assertTrue(len(ingredients) > 0, "Ingredients list should not be empty")

                    # 4. Asserts Instructions exist
                    instructions = scraper.instructions()
                    self.assertIsNotNone(instructions, "Instructions should not be None")
                    self.assertNotEqual(instructions, "", "Instructions should not be empty")

                    print("PASS")

                except Exception as e:  # catch-all error handler
                    print(f"FAIL ({e})")
                    self.fail(f"Failed to scrape {url}: {e}")
                
        print("=== RECIPE SCRAPING TESTS COMPLETE ===\n")

if __name__ == "__main__":
    # verbosity=2 ensures the test runner prints the method names as they run
    unittest.main(verbosity=2)
