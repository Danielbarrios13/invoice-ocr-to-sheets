"""Invoice OCR to Google Sheets.

Upload an invoice (PDF or image); Gemini extracts the key fields as JSON
and the row is appended to a Google Sheet.
"""
import json
import os

from flask import Flask, jsonify, request
from google import genai
from google.genai import types
import gspread

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
SHEET_ID = os.environ["SHEET_ID"]
FIELDS = ["supplier", "tax_id", "invoice_number", "date", "currency", "subtotal", "tax", "total"]

PROMPT = (
    "Extract these fields from the invoice and answer only with JSON: "
    + ", ".join(FIELDS)
    + ". Use null for missing fields. Dates as YYYY-MM-DD. Numbers without thousands separators."
)

app = Flask(__name__)
client = genai.Client()  # reads GEMINI_API_KEY
sheet = gspread.service_account().open_by_key(SHEET_ID).sheet1


def extract(data: bytes, mime: str) -> dict:
    resp = client.models.generate_content(
        model=MODEL,
        contents=[types.Part.from_bytes(data=data, mime_type=mime), PROMPT],
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    parsed = json.loads(resp.text)
    return {f: parsed.get(f) for f in FIELDS}


@app.post("/invoices")
def upload():
    f = request.files.get("file")
    if not f:
        return jsonify(error="send the invoice in the 'file' field"), 400
    if f.mimetype not in {"application/pdf", "image/png", "image/jpeg"}:
        return jsonify(error="only PDF, PNG or JPEG"), 415
    row = extract(f.read(), f.mimetype)
    sheet.append_row([row[k] for k in FIELDS], value_input_option="USER_ENTERED")
    return jsonify(row), 201


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))
