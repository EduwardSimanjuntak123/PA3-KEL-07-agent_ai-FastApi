import re

def extract_gd_prefix(prompt: str):
    """
    Tangkap pola:
    - gd5
    - gd 5
    - GD 7
    """
    match = re.search(r"\bgd\s*(\d+)\b", prompt.lower())
    if match:
        number = match.group(1)
        return f"GD{number}"
    return None