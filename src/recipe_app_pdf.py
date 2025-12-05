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

# Imports the normalization logic from utils helper file to ensure PDF compatibility
from utils import normalize_fraction_text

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
        
        # Check for yields in the scraper
        yield_data = self.scraper.yields() if self.scraper.yields() else None

        # Calls the updated create_pdf function with the yield data
        create_pdf(
            self.scraper.title(), 
            self.get_cleaned_ingredients(), 
            self.scraper.instructions(),
            yield_text=yield_data
        )

# --- NOW A STANDALONE FUNCTION ---
def create_pdf(title, ingredients_list, instructions_text, yield_text=None):
    """
    Generates the PDF. 
    Updated to accept an optional 'yield_text' argument to display above ingredients.
    """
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

        # 2. Yield (Optional - Added above Ingredients)
        if yield_text:
            # Displays as "Yield: 4 Servings" in bold/normal text
            story.append(Paragraph(f"<b>Yield:</b> {yield_text}", styles['Heading3']))
            story.append(Spacer(1, 12))

        # 3. Ingredients
        story.append(Paragraph("<b>Ingredients</b>", styles['Heading2']))

        for ingredient in ingredients_list:
            # This guarantees that if create_pdf is called from anywhere else,
            # it still handles Unicode fractions (½) correctly by converting to ASCII (1/2).
            clean_ing = normalize_fraction_text(ingredient)
            story.append(Paragraph(f"• {clean_ing}", styles['Normal']))

        story.append(Spacer(1, 12))

        # 4. Instructions
        story.append(Paragraph("<b>Instructions</b>", styles['Heading3']))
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