import os
from dotenv import load_dotenv
from gutenberg_cleaner import simple_cleaner
from nltk.tokenize import word_tokenize
import re
import nltk

# Load environment variables from .env file
load_dotenv()

# Constants loaded from environment variables
RAW_FOLDER = os.getenv("RAW_FOLDER")  # Directory for raw text files
PROCESSED_FOLDER = os.getenv("PROCESSED_FOLDER")  # Directory for processed text files

# Download the NLTK tokenizer models
nltk.download('punkt')

def clean_text(text: str) -> str:
    """
    Clean the text by removing unwanted characters and formatting it.

    Args:
        text (str): The raw text to clean.

    Returns:
        str: The cleaned text.
    """
    # Clean the text using the simple cleaner from gutenberg_cleaner
    cleaned_text = simple_cleaner(text)
    
    # Replace multiple spaces with a single space
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    
    # Remove special characters
    cleaned_text = re.sub(r'[^\w\s]', '', cleaned_text)
    
    return cleaned_text

def tokenize_text(text: str) -> list[str]:
    """
    Tokenize the text into words.

    Args:
        text (str): The text to tokenize.

    Returns:
        list[str]: A list of lowercase tokens.
    """
    # Tokenize the text into words using NLTK's word_tokenize
    tokens = word_tokenize(text)
    
    # Convert all tokens to lowercase
    tokens = [token.lower() for token in tokens]
    
    return tokens

def process_books(raw_folder: str, processed_folder: str):
    """
    Process all books in the raw folder: clean and tokenize the text, then save to the processed folder.

    Args:
        raw_folder (str): Path to the folder containing raw text files.
        processed_folder (str): Path to the folder to save processed text files.
    """
    # Ensure the processed folder exists; create it if necessary
    os.makedirs(processed_folder, exist_ok=True)
    
    # Iterate over all files in the raw_folder
    for filename in os.listdir(raw_folder):
        if filename.endswith('.txt'):
            processed_file_path = os.path.join(processed_folder, filename)
            
            # Skip processing if the file has already been processed
            if os.path.exists(processed_file_path):
                print(f"{filename} already processed.")
                continue
            
            # Construct the path for the raw file
            file_path = os.path.join(raw_folder, filename)
            
            # Read the content of the raw file
            with open(file_path, 'r', encoding='utf-8') as file:
                book_text = file.read()
            
            # Clean and tokenize the text
            cleaned_text = clean_text(book_text)
            tokens = tokenize_text(cleaned_text)
            
            # Write the processed tokens to the new file
            with open(processed_file_path, 'w', encoding='utf-8') as file:
                file.write(' '.join(tokens))
            
            print(f"Processed {filename}")

if __name__ == "__main__":
    # Process books using the directories specified in the environment variables
    process_books(RAW_FOLDER, PROCESSED_FOLDER)
