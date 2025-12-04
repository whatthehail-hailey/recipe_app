"""
Final Project - Recipe Scraper Application - With PDF Generation
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from recipe_app import RecipeApp 

class RecipeAppWithPDF(RecipeApp):
    def __init__(self, root):
        super().__init__(root)
        
        # Adds the new "Save to PDF" button
        self.pdf_button = ttk.Button(self.root, text="Save to PDF", command=self.save_to_pdf)
        self.pdf_button.pack(side="bottom", pady=(5, 5))

    def save_to_pdf(self):
        """Logic to grab scraper data and generate a PDF."""
        if not self.scraper:
            messagebox.showwarning("No Data", "Please scrape a recipe first.")
            return
        
        # CHANGED: Call the new parent method 'get_cleaned_ingredients'
        create_pdf(self.scraper.title(), self.get_cleaned_ingredients(), self.scraper.instructions())

# --- NOW A STANDALONE FUNCTION (This allows recipe_app_scaled to use the logic) ---
def create_pdf(title, ingredients_list, instructions_text):
    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf")]
    )
    
    if not file_path:
        return

    try:
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # 1. Title (Recipe Name)
        story.append(Paragraph(title, styles['Title']))
        story.append(Spacer(1, 12))

        # 2. Ingredients
        story.append(Paragraph("<b>Ingredients</b>", styles['Heading2']))

        # MODIFICATION: The cleaning loop and dictionary have been removed as cleaned_ingredients is now present in recipe_app.py
        # This function now assumes 'ingredients_list' is passed in already cleaned.
        for ingredient in ingredients_list:
            story.append(Paragraph(f"• {ingredient}", styles['Normal']))

        story.append(Spacer(1, 12))

        # 3. Instructions
        story.append(Paragraph("<b>Instructions</b>", styles['Heading2']))
        if instructions_text:
            for line in instructions_text.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, styles['Normal']))
                    story.append(Spacer(1, 6))

        doc.build(story)
        messagebox.showinfo("Success", "Recipe saved to PDF successfully!")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to save PDF: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeAppWithPDF(root)
    root.mainloop()
