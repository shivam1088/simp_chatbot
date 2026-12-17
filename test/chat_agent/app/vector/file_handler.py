# # app/file_handler/file_handler_api.py

# import requests
# import base64
# from app.core import settings

# session = requests.Session()

# def extract_text(file_bytes: bytes, filename: str, image_train: bool) -> str:
#     try:
#         encoded_file = base64.b64encode(file_bytes).decode("utf-8")

#         payload = {
#             "file": encoded_file,
#             "base64": True,
#             "perform_ocr": image_train,
#             "image_desc": False
#         }

#         response = session.post(
#             file_base64=file_base64,
#             base64 = True,
#             json=payload,
#             timeout=120
#         )
#         response.raise_for_status()

#         result = response.json()

#     except requests.exceptions.RequestException as e:
#         raise Exception(f"File handler error: {str(e)}")

#     text_parts = []
#     for doc in result.get("documents", []):
#         content = doc.get("page_content")
#         if content:
#             text_parts.append(content.strip())

#     text = "\n\n".join(text_parts).strip()

#     if not text:
#         text = (
#             result.get("text")
#             or result.get("raw_text")
#             or result.get("content")
#             or ""
#         ).strip()

#     return text


# app/file_handler/file_handler_api.py

import os
import io
from typing import Optional
from docx import Document
import PyPDF2
import pandas as pd
import csv

def extract_text(file_bytes: bytes, filename: str, image_train: bool) -> str:
    """
    Extract text from file using local logic.
    
    Args:
        file_bytes: The file content as bytes
        filename: Name of the file
        image_train: Whether to perform OCR on images (currently only False is implemented)
    
    Returns:
        Extracted text from the file
    """
    # If image_train is True, return message that OCR is not implemented
    if image_train:
        return "OCR for images is not implemented in this version"
    
    # Detect file type by extension
    file_extension = os.path.splitext(filename)[1].lower()
    
    extracted_text = ""
    
    # PDF files
    if file_extension == ".pdf":
        extracted_text = extract_from_pdf(file_bytes)
    
    # Word documents
    elif file_extension in [".docx", ".doc"]:
        extracted_text = extract_from_docx(file_bytes)
    
    # Excel files
    elif file_extension in [".xlsx", ".xls"]:
        extracted_text = extract_from_excel(file_bytes)
    
    # CSV files
    elif file_extension == ".csv":
        extracted_text = extract_from_csv(file_bytes)
    
    # Text files
    elif file_extension in [".txt", ".md"]:
        extracted_text = extract_from_text(file_bytes)
    
    # HTML files
    elif file_extension in [".html", ".htm"]:
        extracted_text = extract_from_html(file_bytes)
    
    # Images (without OCR)
    elif file_extension in [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"]:
        extracted_text = "Image files cannot be processed without OCR. Please upload a document file (PDF, DOCX, TXT, etc.)"
    
    else:
        # Try to decode as text if possible
        try:
            extracted_text = file_bytes.decode('utf-8')
        except UnicodeDecodeError:
            extracted_text = f"Unsupported file type: {file_extension}. Please upload a supported document format (PDF, DOCX, TXT, CSV, Excel, etc.)"
    
    return extracted_text.strip()


def extract_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF file."""
    text_parts = []
    
    try:
        with io.BytesIO(file_bytes) as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                if text and text.strip():
                    text_parts.append(f"--- Page {page_num} ---\n{text.strip()}")
    
    except Exception as e:
        text_parts.append(f"Error extracting PDF text: {str(e)}")
    
    return "\n\n".join(text_parts)


def extract_from_docx(file_bytes: bytes) -> str:
    """Extract text from Word document."""
    text_parts = []
    
    try:
        with io.BytesIO(file_bytes) as docx_file:
            doc = Document(docx_file)
            
            # Extract from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text and paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())
            
            # Extract from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_parts.append(" | ".join(row_text))
    
    except Exception as e:
        text_parts.append(f"Error extracting Word document text: {str(e)}")
    
    return "\n".join(text_parts)


def extract_from_excel(file_bytes: bytes) -> str:
    """Extract text from Excel files."""
    text_parts = []
    
    try:
        with io.BytesIO(file_bytes) as excel_file:
            # Read all sheets
            excel_data = pd.ExcelFile(excel_file)
            
            for sheet_name in excel_data.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                
                if not df.empty:
                    text_parts.append(f"\n--- Sheet: {sheet_name} ---\n")
                    
                    # Add column headers
                    headers = [str(col).strip() for col in df.columns]
                    text_parts.append(" | ".join(headers))
                    text_parts.append("-" * 50)
                    
                    # Add rows
                    for idx, row in df.iterrows():
                        row_values = [str(val).strip() if pd.notna(val) else "" for val in row]
                        if any(row_values):
                            text_parts.append(" | ".join(row_values))
                    
                    text_parts.append("")  # Add blank line between sheets
    
    except Exception as e:
        text_parts.append(f"Error extracting Excel text: {str(e)}")
    
    return "\n".join(text_parts)


def extract_from_csv(file_bytes: bytes) -> str:
    """Extract text from CSV files."""
    text_parts = []
    
    try:
        with io.BytesIO(file_bytes) as csv_file:
            csv_content = csv_file.read().decode('utf-8')
            csv_reader = csv.reader(csv_content.splitlines())
            
            for row_num, row in enumerate(csv_reader, 1):
                if row and any(cell.strip() for cell in row):
                    text_parts.append(f"Row {row_num}: {' | '.join(cell.strip() for cell in row)}")
    
    except Exception as e:
        text_parts.append(f"Error extracting CSV text: {str(e)}")
    
    return "\n".join(text_parts)


def extract_from_text(file_bytes: bytes) -> str:
    """Extract text from plain text files."""
    try:
        # Try UTF-8 first
        return file_bytes.decode('utf-8')
    except UnicodeDecodeError:
        try:
            # Try other common encodings
            return file_bytes.decode('latin-1')
        except UnicodeDecodeError:
            return "Error: Unable to decode text file"


def extract_from_html(file_bytes: bytes) -> str:
    """Extract text from HTML files."""
    try:
        from bs4 import BeautifulSoup
        
        html_content = file_bytes.decode('utf-8')
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    except Exception as e:
        return f"Error extracting HTML text: {str(e)}"