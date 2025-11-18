"""
Final Project - Recipe App
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick

"""

import tkinter as tk
from tkinter import ttk, messagebox
from recipe_scrapers import scrape_me
import requests


class RecipeApp:
    def __init__(self, root):
        """
        Initializes the main application.
        """
        self.root = root
        self.root.title("Recipe Scraper")
        self.root.geometry("750x650")
        
        self.scraper = None  # holds the scraper object after a successful scrape

        self.setup_ui()

    def setup_ui(self):  # uses tkinter/ttk to create GUI for url pasting and recipe display
        """
        Defines the display parameters of the UI for a minimal python GUI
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
        # A simple Text widget to show the results.
        self.recipe_text = tk.Text(self.root, wrap="word", font=("Helvetica", 11), height=25)
        self.recipe_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        # ----------------------
        
        # Add tags for simple styling later
        self.recipe_text.tag_configure("h1", font=("Helvetica", 18, "bold"))
        self.recipe_text.tag_configure("h2", font=("Helvetica", 14, "bold"))
        self.recipe_text.config(state="disabled")  # starts as read-only
        # ----------------------

        # --- 3. Status Bar ---
        self.status_label = ttk.Label(self.root, text="Ready. Enter a URL to scrape.", padding="5")
        self.status_label.pack(fill="x", side="bottom")
        # ----------------------

    def scrape_recipe(self):
        """
        The core logic of the entire application: fetches, scrape, and display the recipe.
        """
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Input Error", "Please enter a URL.")
            return

        self.status_label.config(text=f"Scraping {url}...")
        self.root.update_idletasks()  # forces UI to update status label

        # uses a User-Agent to pretend to be a browser, avoiding 403 errors. Had to borrow this as app was facing countless 403 errors prior
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        try:
            # 1. Fetches the HTML content using requests
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()  # checks for HTTP errors (like 404, 500)

            # 2. Passes the HTML to recipe_scrapers
            self.scraper = scrape_me(url, html=response.text)

            # 3. Displays the data
            self.display_recipe()
            self.status_label.config(text="Scrape Successful!")

        except requests.exceptions.RequestException as e:
            self.status_label.config(text="Network Error.")
            messagebox.showerror("Network Error", f"Could not fetch URL: {e}")
        except Exception as e:
            # Catches errors from scrape_me (e.g., unsupported site)
            self.status_label.config(text="Scraping Error.")
            messagebox.showerror("Scraping Error", f"Could not parse recipe: {e}")
            self.scraper = None  # ensures scraper is cleared on failure

    def display_recipe(self):
        """
        Populates the Text widget with data from self.scraper.
        """
        if not self.scraper:
            return

        # Make writable to clear and insert
        self.recipe_text.config(state="normal")
        self.recipe_text.delete("1.0", "end")

        try:
            # Inserts Title
            self.recipe_text.insert("end", self.scraper.title() + "\n", "h1")
            
            # Inserts Yield/Quantity (if available)
            try:
                yields = self.scraper.yields()
                if yields:
                    self.recipe_text.insert("end", f"\nYield: {yields}\n")
            except Exception: pass # Some scrapers don't have .yields()

            # Insert Ingredients
            self.recipe_text.insert("end", "\n--- INGREDIENTS ---\n", "h2")
            for ingredient in self.scraper.ingredients():
                self.recipe_text.insert("end", f"• {ingredient}\n")

            # Inserts Instructions
            self.recipe_text.insert("end", "\n--- INSTRUCTIONS ---\n", "h2")
            self.recipe_text.insert("end", self.scraper.instructions())

        except Exception as e:
            # Handles cases where the scraper object is missing key fields
            self.recipe_text.delete("1.0", "end")
            self.recipe_text.insert("end", f"Error displaying recipe: {e}")
            self.status_label.config(text="Error: Scraper failed to find all data.")

        # Make read-only again
        self.recipe_text.config(state="disabled")


# --- Runs the App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeApp(root)
    root.mainloop()    
    
