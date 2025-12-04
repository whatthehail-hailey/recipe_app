"""
Final Project - Recipe Scraper - Base Application
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick
"""

import tkinter as tk
from tkinter import ttk, messagebox
from recipe_scrapers import scrape_html
import requests

# --- Core Logic of Program - Separated into its own function for tests_*.py ---
def get_recipe_scraper(url):
    """
    Fetches the URL and returns the scraper object.
    Raises exceptions if network or parsing fails.
    This function is UI-agnostic (can be used by tests).
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'  # Likely to return 403 errors if not present
    }
    
    # 1. Fetches HTML
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    # 2. Returns scraper object
    return scrape_html(html=response.text, org_url=url, supported_only=False)  # removed wild_mode and replaced with supported_only due to deprecation
# -------------------------------------------


class RecipeApp:
    def __init__(self, root):
        """
        Initializes the main application.
        """
        self.root = root
        self.root.title("Recipe Scraper")
        self.root.geometry("850x750")
        
        self.scraper = None  # holds the scraper object after a successful scrape

        self.setup_ui()


    def setup_ui(self):
        """
        Defines the display parameters of the UI for a minimal python GUI.
        """
        # --- 1. Input Frame ---
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.pack(fill="x")

        url_label = ttk.Label(input_frame, text="URL:")
        url_label.pack(side="left", padx=(0, 5))

        self.url_entry = ttk.Entry(input_frame, width=70)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=5)

        self.scrape_button = ttk.Button(input_frame, text="Scrape Recipe", command=self.scrape_recipe)
        self.scrape_button.pack(side="left", padx=(5, 0))
        # ----------------------

        # --- 2. Output Area ---
        self.recipe_text = tk.Text(self.root, wrap="word", font=("Helvetica", 11), height=25)
        self.recipe_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.recipe_text.tag_configure("h1", font=("Helvetica", 18, "bold"))
        self.recipe_text.tag_configure("h2", font=("Helvetica", 14, "bold"))
        self.recipe_text.config(state="disabled")
        # ----------------------

        # --- 3. Status Bar ---
        self.status_label = ttk.Label(self.root, text="Ready. Enter a URL to scrape.", padding="5")
        self.status_label.pack(fill="x", side="bottom")
        # ----------------------


    def scrape_recipe(self):
        """
        Handles the UI interaction for scraping.
        """
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Input Error", "Please enter a URL.")
            return

        self.status_label.config(text=f"Scraping {url}...")
        self.root.update_idletasks()

        try:
            # Calls the get_recipe_scraper here 
            self.scraper = get_recipe_scraper(url)

            # Displays the data
            self.display_recipe()
            self.status_label.config(text="Scrape Successful!")

        except requests.exceptions.RequestException as e:
            self.status_label.config(text="Network Error.")
            messagebox.showerror("Network Error", f"Could not fetch URL: {e}")
        except Exception as e:
            self.status_label.config(text="Scraping Error.")
            messagebox.showerror("Scraping Error", f"Could not parse recipe: {e}")
            self.scraper = None

    
    def get_cleaned_ingredients(self):
        """
        Helper method to fetch ingredients and convert Unicode fractions 
        (½) to ASCII (1/2) for safe PDF generation and scaling.
        """
        if not self.scraper:
            return []

        raw_ingredients = self.scraper.ingredients()
        cleaned_ingredients = []

        # Map of Unicode fractions to ASCII
        replacements = {
            "½": " 1/2", "⅓": " 1/3", "⅔": " 2/3", "¼": " 1/4", "¾": " 3/4",
            "⅕": " 1/5", "⅖": " 2/5", "⅗": " 3/5", "⅘": " 4/5",
            "⅙": " 1/6", "⅚": " 5/6", "⅛": " 1/8", "⅜": " 3/8", "⅝": " 5/8", "⅞": " 7/8"
        }

        for line in raw_ingredients:
            for uni, sub in replacements.items():
                if uni in line:
                    line = line.replace(uni, sub)
            # Clean extra spaces
            line = " ".join(line.split())
            cleaned_ingredients.append(line)

        return cleaned_ingredients


    def display_recipe(self):
        """
        Populates the Text widget with data from self.scraper.
        """
        if not self.scraper:
            return

        self.recipe_text.config(state="normal")
        self.recipe_text.delete("1.0", "end")

        try:
            # Inserts Title
            self.recipe_text.insert("end", self.scraper.title() + "\n", "h1")
            # ----------------------
            
            # Inserts Yield/Quantity
            try:
                yields = self.scraper.yields()
                if yields:
                    self.recipe_text.insert("end", f"\nYield: {yields}\n")
            except Exception: 
                pass
            # ----------------------

            # Inserts Ingredients
            self.recipe_text.insert("end", "\n--- INGREDIENTS ---\n", "h2")
            for ingredient in self.scraper.ingredients():
                self.recipe_text.insert("end", f"• {ingredient}\n")
            # ----------------------

            # Inserts Instructions
            self.recipe_text.insert("end", "\n--- INSTRUCTIONS ---\n", "h2")
            raw_instructions = self.scraper.instructions()
            if raw_instructions:
                formatted_instructions = raw_instructions.replace('\n', '\n\n')
                self.recipe_text.insert("end", formatted_instructions)
            # ----------------------

        except Exception as e:
            self.recipe_text.delete("1.0", "end")
            self.recipe_text.insert("end", f"Error displaying recipe: {e}")
            self.status_label.config(text="Error: Scraper failed to find all data.")

        self.recipe_text.config(state="disabled")


# --- Runs the App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeApp(root)
    root.mainloop()
