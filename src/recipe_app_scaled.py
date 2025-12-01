"""
Final Project - Recipe Scraper Application - With Scaling and PDF Generation
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick
"""

import tkinter as tk
from tkinter import ttk
import re
from fractions import Fraction

# IMPORTS THE PARENT CLASS AND THE PDF GENERATOR FUNCTION
# Ensure 'create_pdf' is a standalone function in recipe_app_pdf.py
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
        This handles complex cases like "1 1/2 cups" or "½ tsp".
        """
        if factor == 1.0:
            return ingredient_str

        # 1. CLEANUP: Handles Unicode fractions common in web recipes (e.g., "½ cup")
        # Without this, regex fails on '½' because it's not made of standard ASCII digits.
        replacements = {
            "½": " 1/2", "⅓": " 1/3", "⅔": " 2/3", "¼": " 1/4", "¾": " 3/4",
            "⅕": " 1/5", "⅖": " 2/5", "⅗": " 3/5", "⅘": " 4/5",
            "⅙": " 1/6", "⅚": " 5/6", "⅛": " 1/8", "⅜": " 3/8", "⅝": " 5/8", "⅞": " 7/8"
        }
        
        # Replaces unicode characters with ASCII equivalents
        for uni, sub in replacements.items():
            if uni in ingredient_str:
                ingredient_str = ingredient_str.replace(uni, sub)

        # 2. CLEANUP: Handle "1 and 1/2" pattern (common in some recipe sites)
        # Replaces "1 and 1/3" with "1 1/3" so the regex below sees it as one quantity.
        ingredient_str = re.sub(r'(\d+)\s+and\s+(\d+/\d+)', r'\1 \2', ingredient_str)

        # Cleans up extra spaces (e.g., if "1½" became "1  1/2" after replacement)
        ingredient_str = " ".join(ingredient_str.split())

        # 3. PARSING: Identifies the quantity at the start of the string.
        # Regex Pattern Breakdown:
        # ^             : Anchors to start of string (prevents matching "Serve 2 people")
        # (             : Start Group 1 (The Quantity)
        #   \d+\s+\d+/\d+ : Matches mixed fractions like "1 1/2"
        #   | \d+/\d+     : OR matches simple fractions like "1/2"
        #   | \d*\.?\d+   : OR matches integers/decimals like "1" or "1.5"
        # )             : End Group 1
        # \s+           : Matches the space between quantity and unit
        # (.*)          : Group 2 (The Rest) - matches "cups flour", etc.
        pattern = r"^(\d+\s+\d+/\d+|\d+/\d+|\d*\.?\d+)\s+(.*)"
        match = re.match(pattern, ingredient_str)
   
        if match:
            qty_str, rest = match.groups()
            try:
                # Handles mixed fractions like "1 1/2" by splitting into ["1", "1/2"]
                # Fraction() converts both strings to objects, sum() adds them up.
                parts = qty_str.split()
                val = sum(float(Fraction(p)) for p in parts)
                
                # Performs the math
                new_qty = val * factor

                # --- FORMATTING LOGIC (MAIN QUANTITY) ---
                # Converts decimal result back to a clean fraction.
                # limit_denominator(16) snaps the float to the nearest cooking fraction 
                # (halves, thirds, quarters, eighths, sixteenths).
                f = Fraction(new_qty).limit_denominator(16)
                
                # If denominator is 1, it's a whole number (e.g. 2/1 -> "2")
                if f.denominator == 1:
                    new_qty_str = str(f.numerator)
                else:
                    # Converts improper fraction (e.g. 3/2) to mixed fraction (1 1/2)
                    whole = f.numerator // f.denominator
                    remainder = f.numerator % f.denominator
                    if whole > 0:
                        new_qty_str = f"{whole} {remainder}/{f.denominator}"
                    else:
                        new_qty_str = f"{remainder}/{f.denominator}"
                
                # --- SCALE SECONDARY QUANTITIES (e.g. "(375g)") ---
                # Many recipes include metric weights in parentheses. We should scale these too.
                # Regex looks for: number + optional space + unit (g, kg, oz, ml, lb) inside the 'rest' string
                def scale_match(m):
                    try:
                        num = float(m.group(1))
                        unit = m.group(3) # Group 3 is the unit because Group 2 is the decimal part (\.\d+)?
                        new_num = num * factor
                        # Format: 375.0 -> 375, 375.5 -> 375.5
                        return f"{int(new_num) if new_num.is_integer() else new_num:g}{unit}"
                    except ValueError:
                        return m.group(0)

                # Apply scaling to the 'rest' of the string
                # Pattern matches: (Digits + optional decimals) (Optional Space) (Unit)
                rest = re.sub(r'(\d+(\.\d+)?)\s*(g|kg|oz|lbs?|ml|l)\b', scale_match, rest, flags=re.IGNORECASE)
                
                return f"{new_qty_str} {rest}"
            except ValueError:
                # If parsing fails (unexpected format), returns original string safely
                return ingredient_str
        return ingredient_str

    def get_scaled_ingredients(self):
        """
        Generates the list of scaled strings by calling the original scraper directly.
        This ensures we always scale from the base '1x' data.
        """
        scale = self.get_scale_factor()

        # Checks if scraper exists and has data
        if self.scraper and self.scraper.ingredients:
            original_data = self.scraper.ingredients()
            return [self.parse_and_scale(line, scale) for line in original_data]
        return []

    def display_recipe(self, event=None):
        """
        Fully overrides parent display to show scaled data.
        NOTE: Uses self.recipe_text which is defined in the parent RecipeApp class.
        """
        if not self.scraper: 
            return

        scaled_data = self.get_scaled_ingredients()
        
        # Access the text widget inherited from parent
        self.recipe_text.config(state="normal") # Must unlock to edit
        self.recipe_text.delete("1.0", "end")   # Clear previous content
        
        try:
            # Inserts Title (using parent's "h1" styling tag)
            self.recipe_text.insert("end", self.scraper.title() + "\n", "h1")
            
            # Inserts Yields (Standard parent behavior)
            try:
                yields = self.scraper.yields()
                if yields:
                    self.recipe_text.insert("end", f"\nYield: {yields}\n")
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
        Overrides PDF save to pass scaled data.
        """
        if not self.scraper:
            return

        scaled_ingredients = self.get_scaled_ingredients()
        file_name = f"{self.scraper.title()}.pdf"

        try:
            # Calls the imported standalone function with the SCALED ingredients
            create_pdf(
                self.scraper.title(), 
                scaled_ingredients, 
                self.scraper.instructions()
            )
            tk.messagebox.showinfo("Success", f"Saved to {file_name}")
        except Exception as e:
            tk.messagebox.showerror("Error", f"Could not save PDF: {e}")

    def update_display(self, event=None):
        """Event handler for dropdown selection changes."""
        self.display_recipe()

if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeAppScaled(root)
    root.mainloop()