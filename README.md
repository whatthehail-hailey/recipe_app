# Final Project Report

* **Student Name:** Hailey Hamrick
* **Github Username:** whatthehail-hailey
* **Semester:** Fall 2025
* **Course:** CS5001

## Description

As a fully-employed parent and graduate student, my free time is quite limited. One thing I enjoy doing even with this hectic schedule is cooking and baking. Whether I gather the recipes on my own, or if they are sent to me by my spouse, I possess an ever-growing repository of recipes, many of which are found in various locations. As such, I began to question whether or not it would be feasible for me to create an application in Python that could take recipe URLs, scale the ingredients for different batch sizes, and export PDFs of the recipes for centralized storage on my NAS. My application, _recipe_app_scaled.py_, is the product of this thought experiment. I hope you enjoy it.

## Key Features

* **Recipe Scraping:** Extracts title, ingredients, yields, and instructions from _almost any_ online recipe URL using the `recipe-scrapers` library.
* **Ingredient Scaling:** Allows users to scale recipes (0.5x, 2x, 3x) automatically. This feature handles complex fraction math (e.g., "1 1/2 cups"), Unicode characters (e.g., "½"), and metric weight conversions in parentheses.
* **PDF Export:** Generates professional-looking PDF files of the original or scaled recipes for offline storage.
* **GUI Interface:** Provides a user-friendly graphical interface built with Tkinter.

## Installation Instructions

To run this project locally, ensure you have Python 3 installed. You will need to install the following dependencies:

```bash
pip install recipe-scrapers requests reportlab
```

* `tkinter`: Usually comes pre-installed with Python.
* `recipe-scrapers`: For extracting data from websites.
* `requests`: For HTTP requests.
* `reportlab`: For generating PDF documents.

To start the application:

```bash
python recipe_app_scaled.py
```
## Guide

To use the application, run the main scaled application file.

1. **Launch Application:** Run `python recipe_app_scaled.py` from your terminal. 
    * _`python3 recipe_app_scaled.py` on MacOS/Linux_
2. **Provide Input:** Paste a recipe URL (e.g., from *AllRecipes*, *FoodNetwork*, *SallysBakingAddiction*, *etc.*) into the input field.
3. **Scrape Recipe:** Click "Scrape Recipe". The app will fetch the data and display it in the window.
4. **Scale Recipe (Optional):** Once scraped, a dropdown menu appears. Select "2x", "0.5x", etc., to instantly update the ingredient quantities if you would like to scale the recipe.
5. **Save as PDF:** Click "Save to PDF" to generate a file named after the recipe title.


## Code Review

The project is structured using **Class Inheritance** to keep features modular and organized.

* `RecipeApp` (Base Application): Handles the GUI setup and basic scraping logic.<div align="center">
  <br>
  <img width="853" height="780" alt="recipe_app_MacOS" src="https://github.com/user-attachments/assets/b7ce5b34-2075-4102-baac-15987d399f6b" />
  <br>
  <em>recipe_app.py Interface on MacOS</em>
  <br>
  
  <img width="1700" height="1564" alt="recipe_app_Windows" src="https://github.com/user-attachments/assets/411c537e-2690-44c7-a18b-6e3a17103ceb" />
  <br>
  <em>recipe_app.py Interface on Windows</em>
  <br>
</div>

* `RecipeAppWithPDF` (Child): Inherits from Base and adds the PDF generation button and logic.<div align="center">
  <br>
  <img width="855" height="780" alt="recipe_app_pdf_MacOS" src="https://github.com/user-attachments/assets/8bb819ad-9a9b-4804-8257-44be043177a3" />
  <br>
  <em>recipe_app_pdf.py Interface on MacOS</em>
  <br>
  <img width="1702" height="1560" alt="recipe_app_pdf_Windows" src="https://github.com/user-attachments/assets/d2abb87b-c312-4097-a0d7-f1ccbd6ba2a7" />
  <br>
  <em>recipe_app_pdf.py Interface on Windows</em>
  <br>
</div>

* `RecipeAppScaled` (Grandchild): Inherits from PDF app, injects the scaling dropdown, and overrides the display logic.<div align="center">
  <img width="852" height="779" alt="recipe_app_scaled_MacOS" src="https://github.com/user-attachments/assets/2305e4d9-8f87-4fa1-9c04-0abc4ddd47e7" />
  <br>
  <em>recipe_app_scaled.py Interface on MacOS</em>
  <br>
  <img width="1698" height="1562" alt="recipe_app_scaled_Windows" src="https://github.com/user-attachments/assets/5b767946-fd15-4d77-9d6f-ac881c423c42" />
  <br>
  <em>recipe_app_scaled.py Interface on Windows</em>
  <br>
</div>

## Key Logic: Regex & Scaling

The most complex part of the application is the `parse_and_scale` method in `recipe_app_scaled.py`. It handles normalizing messy ingredient strings (like "1 and 1/2 cups") into mathematical values we can multiply.

```python
def parse_and_scale(self, ingredient_str, factor):
    # ... (Cleanup logic for Unicode fractions like ½) ...

    # Regex finds the leading number/fraction
    pattern = r"^(\d+\s+\d+/\d+|\d+/\d+|\d*\.?\d+)\s+(.*)"
    match = re.match(pattern, ingredient_str)
   
    if match:
        qty_str, rest = match.groups()
        # Splits "1 1/2" into parts, converts to Fraction objects, and sums them
        parts = qty_str.split()
        val = sum(float(Fraction(p)) for p in parts)
        
        new_qty = val * factor

        # limit_denominator(16) snaps decimals back to cooking fractions (e.g. 0.33 -> 1/3)
        f = Fraction(new_qty).limit_denominator(16)
        
        # ... (Formatting logic to return string) ...
```

## Major Challenges

1. **Fraction Parsing:** Web recipes are inconsistent. Some use "1/2", others use "½", and some use "1 and 1/2". I had to implement a clean-up phase using dictionary mapping and Regex substitution to normalize these inputs before scaling.
2. **Secondary Weights:** Many recipes list ingredients like `1 cup (120g) flour`. Initially, my scaler only multiplied the "1 cup". I added a secondary Regex pass to find and scale numbers inside parentheses that are followed by unit weights (g, oz, ml).
3. **Tkinter Inheritance:** Accessing UI elements created in the parent class (like `self.recipe_text`) required careful variable naming and a _barely-passing_ understanding of how `super().__init__` works. Also, just learning how Tkinter functioned, took several YouTube tutorials, blog posts and so much trial and error (the main reason for the gap in commit history. _I broke **everything**, more than once, and my forehead still has marks from where it hit the desk **repeatedly**_.)

## Example Runs

Here are examples of the core features in action using diverse real-world recipes:

### 1. Recipe Scraping
**URL:** `https://sallysbakingaddiction.com/nutella-cream-pie/`
<br>
**Action:** Input URL and click "Scrape Recipe".
<br>
**Result:** The application successfully parses the HTML and populates the display window with:
<br>
* **Title:** Nutella Cream Pie
* **Yields:** 1 9-inch pie (serves 8-10)
* **Ingredients:** Extracted list including "1 and 1/3 cups (375g) Nutella", "8 ounces (225g) full-fat brick style cream cheese", etc.
* **Instructions:** Step-by-step baking instructions with section headers.
<br>
<div align="center"><img width="851" height="778" alt="recipe_scraping_MacOS" src="https://github.com/user-attachments/assets/074decbd-3c12-43d9-949f-91cce7e512d9" />
<br>
<em>Recipe Scraping on MacOS</em>
<br>
</div>

### 2. PDF Generation
**URL:** `https://www.spendwithpennies.com/easy-bread-pudding/`
<br>
**Action:** Click "Save to PDF" after scraping (and optionally scaling).
<br>
**Result:** A file named `Easy Bread Pudding.pdf` is generated in the project directory (or whichever directory is selected by the user during PDF generation).
<br>
* The PDF contains the recipe title, yield, bolded headers for Ingredients/Instructions, and the complete text content formatted for printing.
<br>
<div align="center"><img width="1030" height="824" alt="PDF_Generation_MacOS" src="https://github.com/user-attachments/assets/9720d7bb-bc73-4cf1-84dc-d19c11d0db09" />
<br>
<em>PDF Generation on MacOS</em>
<br>
</div>
   
### 3. Ingredient Scaling (Logic Demo)
**URL:** `https://www.recipetineats.com/chicken-cordon-bleu-easy-fancy/`
<br>
**Action:** Select "3x (Triple)" from the dropdown menu.
<br>
**Result:** The ingredient list updates instantly to reflect the larger batch size.
<br>
* **Original:** "2 small chicken breasts (approx 250g / 8oz each)"
* **Scaled Output:** "6 small chicken breasts (approx 750g / 24oz each)"
* *Note: The app correctly scaled the leading integer (2->6) AND the metric weights inside parentheses (250g->750g).*
<br>
<div align="center"><img width="850" height="779" alt="Ingredient_Scaling_MacOS" src="https://github.com/user-attachments/assets/c3ad0d73-8f39-4e45-a362-9251d1f2ae62" />
<br>
<em>Ingredient Scaling on MacOS</em>
<br>
</div>


## Testing

I utilized Python's `unittest` framework to verify that the scraping, scaling logic, and PDF generation function as intended.

* **`tests_main_app.py`**: Iterates through a list of 6 diverse URLs to ensure the scraper successfully retrieves Titles, Ingredients, and Instructions for every site.
* **`tests_scaling.py`**: Tests specific edge cases for the math logic (e.g., Unicode fractions, secondary weights).
* **`tests_pdf_generation.py`**: Uses `unittest.mock` to simulate a recipe scrape and verify that the "Save to PDF" button successfully creates a file on the disk without requiring internet access.

**Example Test Case (Scaling):**

```python
def test_secondary_weights(self):
    print("8. Testing Secondary Metric Weights in Parentheses:")
    # Should scale 1 cup -> 2 cup AND 120g -> 240g
    self.run_scaling_test("1 cup (120g) flour", 2.0, "2 cup (240g) flour")
```

#### Tests _must_ be run from _src_ directory, as this is where the various _tests*.py_ files reside


To run the pre-built tests (Windows):

```bash
python -m unittest tests_scaling
python -m unittest tests_main_app
python -m unittest tests_pdf_generation
```
To run the pre-built tests (MacOS/Linux):

```bash
python3 -m unittest tests_scaling
python3 -m unittest tests_main_app
python3 -m unittest tests_pdf_generation
```

## Missing Features / What's Next

* **Social Media Integration:** The ability to parse recipe details directly from Instagram or Facebook posts, which often format ingredients differently than standard recipe websites. While this may be the most necessary feature for my use-case, it makes my brain hurt. Time to apply some good ole computational thinking to this problem!
* **PDF Import & Rescaling:** A feature to import existing recipe PDFs created by this app, or other sources and apply new scaling factors to them, accurately reprocessing the text content.
* **Offline Cache:** Saving scraped recipes to a local database (SQL or JSON) so they can be viewed later without an internet connection.

## Final Reflection

*This course has proven itself invaluable as I finally began to understand some of the core principles of computer science. Starting with **Boolean expressions and conditionals**, I learned how to control program flow, which naturally progressed into mastering iteration using **while and for loops**. A significant portion of my growth came from understanding **functions and testing**; applying these concepts allowed me to write modular, verifiable code, which was essential for debugging the scaling logic in this project.*

*Working with data structures like **strings, lists, dictionaries, and sets** gave me the toolkit needed to parse and organize messy recipe data. I also explored **recursion** and **stacks/queues**, which deepened my understanding of how data can be managed efficiently. **Error handling** became a critical skill, ensuring my application wouldn't crash when encountering unexpected web formats. Finally, learning about **Classes and Objects** was transformative, enabling the robust inheritance structure I used to build this application. Combined with concepts of **efficiency (searching & sorting)**, I feel well-prepared to tackle even more complex computer science challenges in the future.*

*I am **extremely** grateful to have attended this course. While I began my Computer Science journey back in 2011, I can confidently say, this is the first time that I feel like I've **truly** grasped some of these concepts. The third time truly is the charm, I suppose. Thank you all for offering up both your knowledge and time; it means more than you know.*
