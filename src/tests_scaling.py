import unittest
import tkinter as tk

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
        # UPDATED: Expected output changed from "0.5 cup" to "1/2 cup" 
        # because the app is now programmed to convert decimals to fractions.
        self.run_scaling_test("1 cup flour", 0.5, "1/2 cup flour")

    def test_no_number_at_start(self):
        print("5. Testing Non-Numeric Ingredients:")
        self.run_scaling_test("Salt and Pepper", 2.0, "Salt and Pepper")

    def test_number_in_middle_ignored(self):
        print("6. Testing Numbers in Middle of String:")
        self.run_scaling_test("Serve 2 people", 2.0, "Serve 2 people")


if __name__ == "__main__":
    # verbosity=2 ensures the test runner prints the method names as they run
    unittest.main(verbosity=2)