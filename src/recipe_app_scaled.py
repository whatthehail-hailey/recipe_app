"""
Final Project - Recipe Scraper Application - With Scaling and PDF Generation
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick
"""

import tkinter as tk
from tkinter import ttk
import tkinter.messagebox
import re
from fractions import Fraction

# Imports the normalization logic so this class can clean its own data
from utils import normalize_fraction_text

# IMPORTS THE PARENT CLASS AND THE PDF GENERATOR FUNCTION
# Ensure 'create_pdf' is a standalone function in recipe_app_pdf.py or it will not function!
from recipe_app_pdf import RecipeAppWithPDF, create_pdf

class RecipeAppScaled(RecipeAppWithPDF):
    def __init__(self, root):
        # 1. Initializes the parent app (builds the standard UI)
        super().__init__(root)
        
        # 2. Initializes the frame for scaling (Hidden initially)
        self.scale_frame = ttk.Frame(self.root, padding="5") 
        
        # 3. Creates the dropdown controls
        self._initialize_scaling_controls()

        # 4. Hides the PDF button initially
        if hasattr(self, 'pdf_button'):
            self.pdf_button.pack_forget()

    def _initialize_scaling_controls(self):
        """Creates the scaling widgets inside the scale_frame."""
        ttk.Label(self.scale_frame, text="Scale Recipe:").pack(side="left", padx=5)

        self.scale_var = tk.StringVar(value="1x (Original)")
        self.scale_combo = ttk.Combobox(self.scale_frame, textvariable=self.scale_var, state="readonly", width=15)
        self.scale_combo['values'] = ("0.5x (Half)", "1x (Original)", "2x (Double)", "3x (Triple)")
        self.scale_combo.pack(side="left", padx=5)
        self.scale_combo.bind("<<ComboboxSelected>>", self.update_display)

    def scrape_recipe(self):
        """Overrides parent scrape to reveal UI on success."""
        super().scrape_recipe()

        if self.scraper:
            self.show_scaling_ui()

    def show_scaling_ui(self):
        """Reveals the scaling tools and PDF button."""
        if not self.scale_frame.winfo_ismapped():
            self.scale_frame.pack(side="top", fill="x", after=self.url_entry.master)
            self.pdf_button.pack(side="bottom", pady=(5, 5))

    def get_scale_factor(self):
        """Calculates the multiplier from the Dropdown."""
        selection = self.scale_var.get()
        if "0.5x" in selection: 
            return 0.5
        if "2x" in selection: 
            return 2.0
        if "3x" in selection: 
            return 3.0
        return 1.0

    def parse_and_scale(self, ingredient_str, factor):
        """
        Regex logic to find numbers, multiply them, and format nicely as fractions.
        Now ALWAYS runs cleanup to ensure PDF compatibility (ASCII fractions).
        """
        
        # Step A: Normalizes Unicode characters (e.g., ½ -> 1/2) using the utility helper file
        ingredient_str = normalize_fraction_text(ingredient_str)

        # Step B: Handles "1 and 1/2" pattern -> "1 1/2"
        ingredient_str = re.sub(r'(\d+)\s+and\s+(\d+/\d+)', r'\1 \2', ingredient_str)

        # Step C: Cleans-up extra spaces
        ingredient_str = " ".join(ingredient_str.split())

        # --- HELPER: MATH LOGIC ---
        def scale_value_str(val_str):
            """Takes a string like '1 1/2', scales it, returns nice string."""
            try:
                parts = val_str.split()
                val = sum(float(Fraction(p)) for p in parts)
                new_qty = val * factor
                
                f = Fraction(new_qty).limit_denominator(16)
                if f.denominator == 1:
                    return str(f.numerator)
                    return str(f.numerator)
                else:
                    whole = f.numerator // f.denominator
                    remainder = f.numerator % f.denominator
                    if whole > 0:
                        return f"{whole} {remainder}/{f.denominator}"
                    else:
                        return f"{remainder}/{f.denominator}"
            except:
                return val_str

        # --- HELPER: SECONDARY WEIGHTS ---
        def scale_secondary(rest_str):
            """Scales things like (375g) inside the description."""
            def repl(m):
                try:
                    num = float(m.group(1))
                    unit = m.group(3)
                    new_num = num * factor
                    return f"{int(new_num) if new_num.is_integer() else new_num:g}{unit}"
                except: 
                    return m.group(0)
            return re.sub(r'(\d+(\.\d+)?)\s*(g|kg|oz|lbs?|ml|l)\b', repl, rest_str, flags=re.IGNORECASE)

        # Define the regex pattern for a single number (integers, fractions, mixed)
        # Matches: "1 1/2", "1/2", "1", "1.5"
        num_pat = r"(\d+\s+\d+/\d+|\d+/\d+|\d*\.?\d+)"

        # --- 2. CHECK FOR RANGES FIRST (e.g. "12-18" or "10 to 12") ---
        # Pattern: ^Number + (hyphen OR 'to') + Number + Rest
        # Uses (?: ... ) for non-capturing groups around the separators
        range_pattern = f"^{num_pat}\\s*(?:[-–—]|to)\\s*{num_pat}\\s+(.*)"
        range_match = re.match(range_pattern, ingredient_str, re.IGNORECASE)

        if range_match:
            qty1, qty2, rest = range_match.groups()
            
            # Scale both numbers
            new_qty1 = scale_value_str(qty1)
            new_qty2 = scale_value_str(qty2)
            
            # Scale weights in the rest
            new_rest = scale_secondary(rest)
            
            return f"{new_qty1} - {new_qty2} {new_rest}"

        # --- 3. CHECK FOR SINGLE QUANTITY ---
        single_pattern = f"^{num_pat}\\s+(.*)"
        single_match = re.match(single_pattern, ingredient_str)

        if single_match:
            qty, rest = single_match.groups()
            
            new_qty = scale_value_str(qty)
            new_rest = scale_secondary(rest)
            
            return f"{new_qty} {new_rest}"

        # Fallback: Just return the cleaned string
        return ingredient_str

    def get_scaled_ingredients(self):
        """
        Generates the list of scaled strings by calling the original scraper directly.
        This ensures we always scale from the base '1x' data.
        """
        scale = self.get_scale_factor()

        # Checks if scraper exists
        if self.scraper:
            # We get the list from the parent, then parse_and_scale cleans and scales it
            original_data = self.get_cleaned_ingredients()
            return [self.parse_and_scale(line, scale) for line in original_data]
        return []

    def display_recipe(self, event=None):
        """
        Fully overrides parent display to show scaled data.
        """
        if not self.scraper: 
            return

        # 1. Get scale factor and ingredients
        scale = self.get_scale_factor()
        scaled_data = self.get_scaled_ingredients()
        
        # Access the text widget inherited from parent
        self.recipe_text.config(state="normal") # Must unlock to edit
        self.recipe_text.delete("1.0", "end")   # Clear previous content
        
        try:
            # Inserts Title (using parent's "h1" styling tag)
            self.recipe_text.insert("end", self.scraper.title() + "\n", "h1")
            
            # Inserts Yields (SCALED via helper)
            try:
                raw_yield = self.scraper.yields()
                if raw_yield:
                    scaled_yield = self.parse_and_scale(raw_yield, scale)
                    self.recipe_text.insert("end", f"\nYield: {scaled_yield}\n")
            except Exception: 
                pass

            # Inserts SCALED Ingredients (using parent's "h2" styling tag)
            self.recipe_text.insert("end", "\n--- INGREDIENTS ---\n", "h2")
            for line in scaled_data:
                self.recipe_text.insert("end", f"• {line}\n")
            
            # Inserts Instructions (using parent's "h2" styling tag)
            self.recipe_text.insert("end", "\n--- INSTRUCTIONS ---\n", "h2")
            self.recipe_text.insert("end", self.scraper.instructions())
            
        except Exception as e:
            self.recipe_text.insert("end", f"Error displaying recipe: {e}")

        self.recipe_text.config(state="disabled") # Lock to prevent user typing

    def save_to_pdf(self):
        """
        Overrides PDF save to pass scaled data and scaled yield as a separate argument.
        NOTE: This requires updating create_pdf in recipe_app_pdf.py to accept 4 arguments.
        """
        if not self.scraper:
            return

        scaled_ingredients = self.get_scaled_ingredients()
        
        # Calculate scaled yield
        scale = self.get_scale_factor()
        raw_yield = self.scraper.yields()
        scaled_yield = self.parse_and_scale(raw_yield, scale) if raw_yield else ""
        
        try:
            # Call create_pdf with the new 4th argument (scaled_yield)
            create_pdf(
                self.scraper.title(), 
                scaled_ingredients, 
                self.scraper.instructions(),
                scaled_yield # <--- This is the new, separate argument
            )
        except TypeError as e:
            tk.messagebox.showerror("Error", 
                f"Could not save PDF: {e}. You must update the signature of 'create_pdf' "
                "in recipe_app_pdf.py to accept four arguments: (title, ingredients, instructions, yield_text)."
            )
        except Exception as e:
            tk.messagebox.showerror("Error", f"Could not save PDF: {e}")

    def update_display(self, event=None):
        """Event handler for dropdown selection changes."""
        self.display_recipe()

if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeAppScaled(root)
    root.mainloop()
