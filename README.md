# 📄 Tax Invoice Reader & AI Field Extraction Engine:

A web-based application that processes PDF/Image tax invoices, enhances visual clarity, and extracts user-requested fields using AI-driven document understanding (Gemini API). The system produces clean, standardized JSON output.

## Key Features
### 1. Automated Preprocessing
   
- PDF → PNG conversion using pdf2image

- Brightness, contrast, and sharpness enhancement using Pillow

- Multi-page PDF support

### 2. AI-Powered Extraction

- Uses Google Gemini 2.5 Flash Lite for field extraction

- No OCR libraries used — the AI handles interpretation directly

- Works across any invoice format or layout

### 3. Strict Query-Based Extraction

- User can request specific fields (e.g., invoice_number, gstin, date, irn, total_amount)

- Only requested fields are extracted

- Missing fields automatically return null

- Output is always a single JSON object

### 4. File Handling

- Uploaded invoices stored in /uploads

- Generated JSON files saved to /outputs

- Secure download endpoint included

### 5. Simple Web UI

- Upload invoice

- Enter field extraction prompt

- View JSON output on screen

- Download JSON file

## Project Architecture:

/uploads             → stores uploaded invoices

/outputs             → stores extracted JSON files

templates/index.html → frontend UI

app.py               → main Flask backend

.env                 → stores API key

## Workflow Overview

* User uploads a PDF/Image invoice

* System preprocesses file 

* Preprocessed images are uploaded to Gemini

* Strict extraction prompt enforces JSON-only output

* Gemini returns structured JSON

* JSON is saved to /outputs and displayed in UI

## Installation & Setup

1. Clone the repository

   git clone repo-url
   
   cd project-folder

2. Install dependencies

   pip install -r requirements.txt

3. Create a .env file

   GEMINI_API_KEY=your_api_key_here

4. Update Poppler path (Windows only)

   Inside app.py:
   
     POPPLER_PATH = r"C:\path\to\poppler\bin"

5. Run the application

   python app.py
