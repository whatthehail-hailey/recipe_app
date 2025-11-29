import tkinter as tk
from tkinter import ttk
import re
from fractions import Fraction

# IMPORT THE PREVIOUS PDF APP
# Ensure recipe_app_pdf.py is in the same folder
from recipe_app_pdf import RecipeAppWithPDF

class RecipeAppScaled(RecipeAppWithPDF):
    def __init__(self, root):
        # 1. Initialize the parent app (builds the standard UI)
        super().__init__(root)
        
        # 2. Initialize the frame for scaling, but DO NOT pack it yet (Hide it)
        self.scale_frame = ttk.Frame(self.root, padding="5") 
        
        # 3. Create only the dropdown controls inside the hidden frame
        self._initialize_scaling_controls()

        # 4. Hide the PDF button initially (it will be shown after scraping)
        if hasattr(self, 'pdf_button'):
            self.pdf_button.pack_forget()
        
        # Internal variable to prevent infinite loops during data swapping
        self._original_ingredients_method = None

    def _initialize_scaling_controls(self):
        """Creates the scaling widgets inside the scale_frame."""
        ttk.Label(self.scale_frame, text="Scale Recipe:").pack(side="left", padx=5)
        
        # Dropdown
        self.scale_var = tk.StringVar(value="1x (Original)")
        self.scale_combo = ttk.Combobox(self.scale_frame, textvariable=self.scale_var, state="readonly", width=15)
        self.scale_combo['values'] = ("0.5x (Half)", "1x (Original)", "2x (Double)", "3x (Triple)")
        self.scale_combo.pack(side="left", padx=5)
        self.scale_combo.bind("<<ComboboxSelected>>", self.update_display)

    def scrape_recipe(self):
        """
        Overrides the parent scrape method to reveal UI on success.
        """
        # Run the original logic
        super().scrape_recipe()
        
        # If successful (scraper object exists), show the extra tools
        if self.scraper:
            self.show_scaling_ui()

    def show_scaling_ui(self):
        """Reveal the scaling tools and PDF button."""
        # Check if already packed to avoid redundancy
        if not self.scale_frame.winfo_ismapped():
            # Pack below the input frame (self.url_entry.master is the input frame)
            self.scale_frame.pack(side="top", fill="x", after=self.url_entry.master)
            
            # Show the PDF button at the bottom
            self.pdf_button.pack(side="bottom", pady=(5, 5))

    def get_scale_factor(self):
        """Calculates the multiplier from the Dropdown selection."""
        selection = self.scale_var.get()
        
        if "0.5x" in selection:
            return 0.5
        if "2x" in selection:
            return 2.0
        if "3x" in selection:
            return 3.0
        
        return 1.0 # Default to 1x

    def parse_and_scale(self, ingredient_str, factor):
        """Regex logic to find numbers and multiply them."""
        if factor == 1.0:
            return ingredient_str

        # Regex: Finds leading numbers (1, 1.5, 1/2, 1 1/2)
        pattern = r"^(\d+\s+\d+/\d+|\d+/\d+|\d*\.?\d+)\s(.*)"
        match = re.match(pattern, ingredient_str)
        
        if match:
            qty_str, rest = match.groups()
            try:
                # Handle mixed fractions like "1 1/2" by splitting
                parts = qty_str.split()
                val = sum(float(Fraction(p)) for p in parts)
                
                new_qty = val * factor
                # Format: remove .0 if integer to keep it clean (e.g. "2" instead of "2.0")
                new_qty_str = f"{new_qty:g}"
                return f"{new_qty_str} {rest}"
            except ValueError:
                return ingredient_str
        return ingredient_str

    def get_scaled_ingredients(self):
        """
        Generates the list of scaled strings.
        IMPORTANT: Must use self._original_ingredients_method to get raw data.
        """
        if not self._original_ingredients_method:
            return []

        scale = self.get_scale_factor()
        # Call the SAVED method, not self.scraper.ingredients() (which is swapped)
        original_data = self._original_ingredients_method()
        
        return [self.parse_and_scale(line, scale) for line in original_data]

    def display_recipe(self, event=None):
        """Override display to inject scaled data."""
        if not self.scraper: 
            return

        # 1. Save the real method so we can call it inside get_scaled_ingredients
        self._original_ingredients_method = self.scraper.ingredients
        
        # 2. Swap the method on the scraper object
        self.scraper.ingredients = self.get_scaled_ingredients
        
        try:
            # 3. Call parent display (which uses self.scraper.ingredients)
            super().display_recipe()
        finally:
            # 4. Restore the real method immediately
            self.scraper.ingredients = self._original_ingredients_method
            self._original_ingredients_method = None

    def save_to_pdf(self):
        """Override PDF save to inject scaled data."""
        if not self.scraper:
            return

        # Same swap logic as display_recipe
        self._original_ingredients_method = self.scraper.ingredients
        self.scraper.ingredients = self.get_scaled_ingredients
        
        try:
            super().save_to_pdf()
        finally:
            self.scraper.ingredients = self._original_ingredients_method
            self._original_ingredients_method = None

    def update_display(self, event=None):
        """Triggered by UI events."""
        self.display_recipe()

if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeAppScaled(root)
    root.mainloop()