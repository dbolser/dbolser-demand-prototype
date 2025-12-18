from bs4 import BeautifulSoup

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