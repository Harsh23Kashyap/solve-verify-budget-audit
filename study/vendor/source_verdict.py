# Verbatim functions from nishadsinghi/sc-genrm-scaling2889bce, Apache2.0.
import re

def check_solution_status(text):
    """
    Check if a solution is marked as correct or incorrect in the given text.
    
    Args:
        text (str): The text to analyze
        
    Returns:
        bool or None: True if correct, False if incorrect, None if no status found
    """
    # Convert text to lowercase for case-insensitive matching
    text = text.lower()
    
    # Define patterns for solution status indicators
    patterns = [
        r'solution\s+status\s*:?\s*[\[\(]?\s*incorrect\s*[\]\)]?',
        r'solution\s+status\s*:?\s*[\[\(]?\s*correct\s*[\]\)]?',
        r'status\s*:?\s*[\[\(]?\s*incorrect\s*[\]\)]?',
        r'status\s*:?\s*[\[\(]?\s*correct\s*[\]\)]?',
        r'assessment\s*:?\s*[\[\(]?\s*incorrect\s*[\]\)]?',
        r'assessment\s*:?\s*[\[\(]?\s*correct\s*[\]\)]?'
    ]
    
    # Check for incorrect first (as it's more specific)
    for pattern in patterns:
        if 'incorrect' in pattern and re.search(pattern, text):
            return False
            
    # Then check for correct
    for pattern in patterns:
        if 'correct' in pattern and re.search(pattern, text):
            return True
    
    # If neither is found, return None
    return None

def extract_final_verification(input_str):
    """
    Detects if a string contains a question about correctness and extracts the final "Yes" or "No" answer.

    Args:
        input_str (str): Input string to analyze.

    Returns:
        bool or None: True if the answer is "Yes", False if "No", None if pattern not found.
    """

    # Strip leading/trailing whitespaces
    text = input_str.strip()

    # Define the pattern to match the question and capture the answer part
    pattern = r"(?i)Is the (?:answer|solution) correct(?:\s*\(yes/no\))?\??\**\s*(.+)$"

    match = re.search(pattern, text)
    if match:
        answer_part = match.group(1)

        # Remove LaTeX commands like \boxed{...} or \text{...}
        # This pattern removes LaTeX commands and keeps the text inside
        answer_text = re.sub(r"\\[a-zA-Z]+\s*{([^{}]+)}", r"\1", answer_part)

        # Remove any remaining LaTeX commands and special characters
        answer_text = re.sub(r"\\[a-zA-Z]+|\{|\}|\(|\)|\*\*|[\^\$\\]", "", answer_text)

        # Convert to lowercase for case-insensitive comparison
        answer_text = answer_text.lower().strip()

        # Check for "yes" or "no" in the processed answer_text
        if "yes" in answer_text:
            return True
        elif "no" in answer_text:
            return False

    return check_solution_status(input_str)
