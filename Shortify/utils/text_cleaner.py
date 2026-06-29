import re
import string

def clean_text(text: str) -> str:
    """
    Cleans text by normalizing whitespace, stripping extra spaces, 
    and resolving inconsistent line breaks.
    """
    if not text:
        return ""
    # Replace multiple whitespace characters (including newlines) with a single space
    cleaned = re.sub(r'\s+', ' ', text)
    return cleaned.strip()

def split_sentences(text: str) -> list:
    """
    Splits text into sentences using regex.
    Handles abbreviations (e.g., Mr., Dr., etc.) and basic punctuation.
    """
    if not text:
        return []
    
    # Pre-process text to avoid splitting on common abbreviations
    # Add common abbreviations to avoid false positive splits
    abbreviations = [
        "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "inc", "corp", "co", "approx",
        "vs", "e.g", "i.e", "a.m", "p.m", "gen", "rep", "sen", "st", "al"
    ]
    
    # We use a regex lookbehind/lookahead that handles standard sentence endings
    # and ignores abbreviation dots.
    # Split on period, question mark, or exclamation mark followed by whitespace.
    raw_sentences = re.split(r'(?<=[.!?])\s+', text)
    
    sentences = []
    current_sentence = []
    
    for sentence in raw_sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        current_sentence.append(sentence)
        
        # Check if the last word of the sentence looks like an abbreviation
        # e.g., "Mr." or "Dr."
        words = sentence.split()
        if words:
            last_word = words[-1].lower().rstrip('.!?')
            if last_word in abbreviations:
                # Keep merging with the next split element
                continue
        
        # If not an abbreviation, we finalize the sentence
        sentences.append(" ".join(current_sentence))
        current_sentence = []
        
    if current_sentence:
        sentences.append(" ".join(current_sentence))
        
    return [s for s in sentences if len(s.strip()) > 0]

def extract_words(text: str) -> list:
    """
    Tokenizes text into lowercase words, stripping punctuation.
    """
    if not text:
        return []
    
    # Lowercase and replace punctuation with spaces, then split
    text_lower = text.lower()
    # Create translation table to remove punctuation
    translator = str.maketrans('', '', string.punctuation)
    clean_words = text_lower.translate(translator).split()
    
    return clean_words
