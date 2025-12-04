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
        
        # Calls the standalone function below
        create_pdf(self.scraper.title(), self.scraper.ingredients(), self.scraper.instructions())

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

        # Map of Unicode fractions to ASCII - Was present in recipe_app_scaled, but was missed in recipe_app_pdf - Now fixed!
        replacements = {
            "½": " 1/2", "⅓": " 1/3", "⅔": " 2/3", "¼": " 1/4", "¾": " 3/4",
            "⅕": " 1/5", "⅖": " 2/5", "⅗": " 3/5", "⅘": " 4/5",
            "⅙": " 1/6", "⅚": " 5/6", "⅛": " 1/8", "⅜": " 3/8", "⅝": " 5/8", "⅞": " 7/8"
        }

        for ingredient in ingredients_list:
            # Check for unicode characters and replace them
            for uni, sub in replacements.items():
                if uni in ingredient:
                    ingredient = ingredient.replace(uni, sub)
            
            # Clean up potential extra spaces caused by the replacement
            ingredient = " ".join(ingredient.split())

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
