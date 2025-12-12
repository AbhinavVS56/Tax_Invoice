import os
import json
import uuid
from typing import List, Optional
from dotenv import load_dotenv
from flask import Flask, render_template, request, send_from_directory
from google import genai
from google.genai import types
from pdf2image import convert_from_path
from PIL import Image, ImageEnhance


load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file!")

POPPLER_PATH = r"C:\Users\Abhinav\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER

client = genai.Client(api_key=API_KEY)


def preprocess_image(img):
    img = img.convert("RGB")
    img = ImageEnhance.Brightness(img).enhance(1.2)
    img = ImageEnhance.Contrast(img).enhance(1.5)
    img = ImageEnhance.Sharpness(img).enhance(2.0)
    return img

def preprocess_input(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    processed_files = []

    if ext == ".pdf":
        pages = convert_from_path(file_path, dpi=300, poppler_path=POPPLER_PATH)
        for i, page in enumerate(pages):
            img = preprocess_image(page)
            path = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4().hex}_page{i+1}.png")
            img.save(path, "PNG")
            processed_files.append(path)
    else:
        img = Image.open(file_path)
        img = preprocess_image(img)
        path = os.path.join(UPLOAD_FOLDER, f"{uuid.uuid4().hex}.png")
        img.save(path, "PNG")
        processed_files.append(path)

    return processed_files


def extract_invoice(file_path, user_prompt):
    uploaded_files = [client.files.upload(file=f) for f in preprocess_input(file_path)]

    query_prompt = f"""
You are a Tax Invoice Data Extraction Engine.

INSTRUCTIONS:
- Extract ONLY the fields explicitly requested by the user.
- Use the EXACT SAME field names provided in the user request.
- If a requested field is not present in the invoice, return null.
- The invoice may follow any format, layout, or template.
- Interpret all content strictly from the uploaded tax invoice.
- Output MUST be a single JSON object only.
- Do NOT include explanations, comments, markdown, or any text outside the JSON.

User Request:
{user_prompt}
"""



    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=[query_prompt] + uploaded_files,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0
        )
    )

    return json.loads(response.text)


@app.route("/", methods=["GET", "POST"])
def index():
    output = None
    prompt = ""

    if request.method == "POST":
        prompt = request.form.get("prompt")
        uploaded_file = request.files.get("file")

        if uploaded_file and uploaded_file.filename:
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], uploaded_file.filename)
            uploaded_file.save(file_path)

            result = extract_invoice(file_path, prompt)

            json_filename = f"output_{uuid.uuid4().hex}.json"
            json_path = os.path.join(app.config["OUTPUT_FOLDER"], json_filename)

            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)

            return render_template("index.html",
                                   output=result,
                                   prompt=prompt,
                                   download=json_filename)

    return render_template("index.html", output=output, prompt=prompt)


@app.route("/download")
def download():
    file = request.args.get("file")

    if not file:
        return "File not specified", 400

    file_path = os.path.join(app.config["OUTPUT_FOLDER"], file)
    if not os.path.exists(file_path):
        return "File not found", 404

    return send_from_directory(
        directory=app.config["OUTPUT_FOLDER"],
        path=file,
        as_attachment=True,
        mimetype="application/json"
    )


if __name__ == "__main__":
    app.run(debug=True)
