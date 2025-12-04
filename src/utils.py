"""
Final Project - Recipe Scraper - Helper File - Utils
===========================
Course:   CS 5001
Semester: Fall 2025
Student:  Hailey Hamrick
"""

def normalize_fraction_text(text):
    """
    Replaces unicode fractions with standard ASCII fractions.
    Example: '½ cup' becomes '1/2 cup'
    """
    replacements = {
        '½': '1/2',
        '⅓': '1/3',
        '⅔': '2/3',
        '¼': '1/4',
        '¾': '3/4',
        '⅛': '1/8',
        '⅜': '3/8',
        '⅝': '5/8',
        '⅞': '7/8'
    }
    
    # Checks if text is valid before trying to replace
    if not text or not isinstance(text, str):
        return text

    for unicode_char, standard_char in replacements.items():
        text = text.replace(unicode_char, standard_char)
        
    return text