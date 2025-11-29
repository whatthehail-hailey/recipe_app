import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from recipe_app import RecipeApp 

class RecipeAppWithPDF(RecipeApp):
    def __init__(self, root):
        # 1. Initializes the original app (builds the original UI)
        super().__init__(root)
        
        # 2. Adds the new "Save to PDF" button
        # We pack it side="bottom" so it appears just above the status bar
        self.pdf_button = ttk.Button(self.root, text="Save to PDF", command=self.save_to_pdf)
        self.pdf_button.pack(side="bottom", pady=(5, 5))

    def save_to_pdf(self):
        """Logic to grab scraper data and generate a PDF."""
        # Ensures we actually have data to save
        if not self.scraper:
            messagebox.showwarning("No Data", "Please scrape a recipe first.")
            return
        
        # Asks user where to save
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        
        if not file_path:
            return # User cancelled

        try:
            # Sets-up the PDF document structure
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []

            # --- ADD CONTENT TO PDF ---

            # 1. Title
            title = self.scraper.title()
            story.append(Paragraph(title, styles['Title']))
            story.append(Spacer(1, 12))

            # 2. Yields (if available)
            try:
                y = self.scraper.yields()
                if y:
                    story.append(Paragraph(f"<b>Yield:</b> {y}", styles['Normal']))
                    story.append(Spacer(1, 12))
            except Exception:
                pass

            # 3. Ingredients
            story.append(Paragraph("<b>Ingredients</b>", styles['Heading2']))
            for ingredient in self.scraper.ingredients():
                # Add bullet points
                story.append(Paragraph(f"• {ingredient}", styles['Normal']))
            story.append(Spacer(1, 12))

            # 4. Instructions
            story.append(Paragraph("<b>Instructions</b>", styles['Heading2']))
            instructions = self.scraper.instructions()
            
            # Splits instructions by newlines to keep formatting clean
            if instructions:
                for line in instructions.split('\n'):
                    if line.strip():
                        story.append(Paragraph(line, styles['Normal']))
                        story.append(Spacer(1, 6))

            # Build the PDF
            doc.build(story)
            messagebox.showinfo("Success", "Recipe saved to PDF successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save PDF: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = RecipeAppWithPDF(root)
    root.mainloop()