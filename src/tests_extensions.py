import unittest
import os
import tkinter as tk
from unittest.mock import MagicMock, patch

# Imports the class we want to test
from recipe_app_scaled import RecipeAppScaled

class TestRecipeScaling(unittest.TestCase):
    """
    Tests the logic for parsing and scaling ingredient strings.
    """

    @classmethod
    def setUpClass(cls):
        # We need a dummy root to instantiate the App, even if we don't show it
        cls.root = tk.Tk()
        cls.root.withdraw() # Hides the window
        cls.app = RecipeAppScaled(cls.root)
        print("\n=== STARTING SCALING LOGIC TESTS ===")

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()
        print("=== SCALING TESTS COMPLETE ===\n")

    def run_scaling_test(self, input_str, factor, expected):
        """Helper to run a test and print verbose output."""
        print(f"   [Input]: '{input_str}'  x  {factor}")
        result = self.app.parse_and_scale(input_str, factor)
        print(f"   [Output]: '{result}'")
        
        if result == expected:
            print("   >>> PASS\n")
        else:
            print(f"   >>> FAIL (Expected '{expected}')\n")
            
        self.assertEqual(result, expected)

    def test_scaling_integers(self):
        print("1. Testing Simple Integer Scaling:")
        self.run_scaling_test("1 cup sugar", 2.0, "2 cup sugar")

    def test_scaling_fractions(self):
        print("2. Testing Simple Fraction Scaling:")
        self.run_scaling_test("1/2 tsp salt", 2.0, "1 tsp salt")

    def test_scaling_mixed_fractions(self):
        print("3. Testing Mixed Fraction Scaling:")
        self.run_scaling_test("1 1/2 tbsp butter", 2.0, "3 tbsp butter")

    def test_scaling_halving(self):
        print("4. Testing Halving Logic:")
        self.run_scaling_test("1 cup flour", 0.5, "0.5 cup flour")

    def test_no_number_at_start(self):
        print("5. Testing Non-Numeric Ingredients:")
        self.run_scaling_test("Salt and Pepper", 2.0, "Salt and Pepper")

    def test_number_in_middle_ignored(self):
        print("6. Testing Numbers in Middle of String:")
        self.run_scaling_test("Serve 2 people", 2.0, "Serve 2 people")


class TestPDFGeneration(unittest.TestCase):
    """
    Tests that the PDF function runs and creates a file.
    """

    @classmethod
    def setUpClass(cls):
        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.app = RecipeAppScaled(cls.root)
        
        # MOCK DATA: We fake a scraper object so we don't need the internet or an active url to run this test
        mock_scraper = MagicMock()
        mock_scraper.title.return_value = "Test Recipe"
        mock_scraper.yields.return_value = "4 servings"
        mock_scraper.ingredients.return_value = [
            "1 cup flour",
            "2 eggs",
            "1/2 cup milk"
        ]
        mock_scraper.instructions.return_value = "Mix everything.\nBake it."
        
        cls.app.scraper = mock_scraper
        cls.test_filename = "test_output.pdf"
        print("=== STARTING PDF GENERATION TESTS ===")

    def tearDown(self):
        # Cleanup: Deletes the test PDF if it was created
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)
            print(f"   [Cleanup]: Deleted temporary file '{self.test_filename}'")
        print("=== PDF TESTS COMPLETE ===\n")

    @patch('tkinter.filedialog.asksaveasfilename')
    @patch('tkinter.messagebox.showinfo') # Suppresses the success popup
    def test_save_to_pdf_creates_file(self, mock_msg, mock_dialog):
        """
        Simulates clicking 'Save PDF' and checks if a file is written.
        """
        print(f"1. Testing PDF Creation as '{self.test_filename}'...")
        
        # 1. Forces the dialog to return our test filename
        mock_dialog.return_value = self.test_filename

        # 2. Runs the save function
        self.app.save_to_pdf()

        # 3. Checks if file exists
        exists = os.path.exists(self.test_filename)
        print(f"   [Check]: File exists? {exists}")
        self.assertTrue(exists, "PDF file was not created")
        
        # 4. Checks if file is not empty
        file_size = os.path.getsize(self.test_filename)
        print(f"   [Check]: File size? {file_size} bytes")
        self.assertGreater(file_size, 0, "PDF file is empty")
        
        print("   >>> PASS")

if __name__ == "__main__":
    # verbosity=2 ensures the test runner prints the method names as they run
    unittest.main(verbosity=2)