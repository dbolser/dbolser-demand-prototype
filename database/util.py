from bs4 import BeautifulSoup
from dateutil import parser
from datetime import datetime
import re



def extract_plain_text(description):
    
    """
    Detects if a string contains HTML. If it does, strips tags and 
    returns plain text. Otherwise, returns the original string.
    """

    if not description or not isinstance(description, str):
        return description

    soup = BeautifulSoup(description, "html.parser")

    if bool(soup.find()):
        return soup.get_text(separator=' ', strip=True)
    
    # If no tags were found, return original text
    return description



def link_from_id(input):

    base = f"https://simpler.grants.gov/opportunity/{input}"

    return base

def standardize_date(date_str):
    """
    Parses a variety of date string formats and returns them 
    in the standard YYYY-MM-DD format.
    """
    try:
        dt = parser.parse(date_str, fuzzy=False)
        return dt.strftime('%Y-%m-%d')
    except (ValueError, OverflowError, TypeError) as e:
        return None



def clean_currency(value):
    if value is None:
        return None
    # Remove '$', ',', and any whitespace
    clean_val = re.sub(r'[^\d.]', '', str(value))
    try:
        return float(clean_val)
    except ValueError:
        return None