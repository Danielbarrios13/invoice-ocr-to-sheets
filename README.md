# Invoice OCR to Google Sheets

Small service that reads invoices (PDF or image) with **Gemini 2.5 Flash** and appends the extracted fields to a **Google Sheet**. Deployable on **Google Cloud Run**.

## What it does
1. `POST /invoices` with the invoice file.
2. Gemini returns supplier, tax ID, invoice number, date, currency, subtotal, tax and total as JSON.
3. The row is added to your sheet, and the JSON is returned.

## Run locally
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_key
export SHEET_ID=your_sheet_id
# service account JSON at ~/.config/gspread/service_account.json, sheet shared with its email
python app.py
curl -F file=@invoice.pdf http://localhost:8080/invoices
```

## Deploy to Cloud Run
```bash
gcloud run deploy invoice-ocr --source . --region us-central1 \
  --set-env-vars SHEET_ID=your_sheet_id --set-secrets GEMINI_API_KEY=gemini-key:latest
```

## Stack
Python, Flask, Gemini API, gspread, Docker, Cloud Run.

Author: Daniel Felipe Barrios Joaqui
