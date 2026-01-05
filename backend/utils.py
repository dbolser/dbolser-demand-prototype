import re

def extract_patent_numbers(text):
    """
    Detects and returns a list of patent numbers from a string.
    Returns the original text if no patent numbers are found.
    """
    # Regex breakdown:
    # (?:[A-Z]{2})?        -> Optional 2-letter country code (e.g., US, EP, JP)
    # \s?                  -> Optional space
    # \d{1,3}(?:,?\d{3})* -> Digits with optional commas (e.g., 10,123,456 or 10123456)
    # (?:[A-Z]\d)?         -> Optional kind code (e.g., B2, A1)
    
    patent_pattern = r'\b(?:[A-Z]{2}\s?)?\d{1,3}(?:,?\d{3})*(?:[A-Z]\d)?\b'
    
    # Find all matches
    matches = re.findall(patent_pattern, text)
    
    # Clean matches (optional: remove commas for standardized output)
    cleaned_matches = [m.replace(',', '').strip() for m in matches]
    
    # Logic: return list if found, otherwise return original text
    return cleaned_matches if cleaned_matches else text

def test_extract_patent_numbers():

    text_1 = "The technology is protected by US 10,123,456 B2 and EP1234567."
    text_2 = "This document contains no specific references."
    text_3 = "US11861747"
    text_4 = "US11861747, US20070244780A1"

    print(f"Result 1: {extract_patent_numbers(text_1)}")
    print(f"Result 2: {extract_patent_numbers(text_2)}")
    print(f"Result 3: {extract_patent_numbers(text_3)}")
    print(f"Result 4: {extract_patent_numbers(text_4)}")

    r = extract_patent_numbers(text_1)

    if isinstance(r,list):
        print("Search for patents: ",r)
    else:
        print("Search text: ",r)

    r = extract_patent_numbers(text_2)

    if isinstance(r,list):
        print("Search for patents: ",r)
    else:
        print("Search text: ",r)

    return


if __name__ == "__main__":


    test_extract_patent_numbers()

