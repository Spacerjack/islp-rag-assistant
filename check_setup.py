import os
import pymupdf
from dotenv import load_dotenv

# Load variables from the .env file into the environment
load_dotenv()

#Check the PDF
pdf_path = "data/raw/ISLP.pdf"
doc = pymupdf.open(pdf_path)
print("PDF opened:", pdf_path)
print("Number of pages:", doc.page_count)

#Check the API key (never print the key itself)
key_found = os.getenv("GROQ_API_KEY") is not None
print("Groq API key found:", key_found)