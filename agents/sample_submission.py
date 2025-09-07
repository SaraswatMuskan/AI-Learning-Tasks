import io
import json
import pytesseract
from PIL import Image
from .base_agent import BaseAgent
from llm_model_selector.ollama_llm import OllamaLLM

class SampleSubmissionValidation(BaseAgent):
    def __init__(self):
        self.llm = OllamaLLM(model="llama3.2:3b")  # Use local Ollama model

    def validate(self, form_json: str, image_bytes: bytes) -> dict:
        """
        Extract password policy text from the screenshot using OCR,
        validate form inputs using LLM, and return structured JSON.
        """

        # Parse form JSON safely
        try:
            json.loads(form_json)
        except Exception:
            return {"status": "error", "message": "Form JSON invalid"}

        # Extract OCR text from screenshot
        try:
            image = Image.open(io.BytesIO(image_bytes))
            extracted_text = pytesseract.image_to_string(image)
        except Exception as e:
            return {"status": "error", "message": "OCR extraction failed", "details": {"error": str(e)}}

        # Build LLM prompt
        example_output = {
            "status": "compliant",
            "message": "The decision on form should be complaint as it fulfills all the criteria in the screenshot given",
        }

        prompt = f"""
You are a **Password Policy Compliance Validator Agent**.

### Task:
Analyze the provided **form inputs** (JSON) and validate them against the **password policy rules** extracted from OCR text.
The **OCR-extracted text** is the authoritative source of truth for the policy.

### Data Provided:
**Form JSON:**
{form_json}

**Extracted Policy Text (OCR):**
{extracted_text}

### Validation Requirements:
1. Compare the extracted password policy rules with the submitted form JSON values.
2. Use the extracted policy text as the **source of truth** — do not assume missing fields.
3. Determine if the form inputs are:
   - **compliant** → all rules match.
   - **not compliant** → mismatches exist.
   - **inconclusive** → insufficient or conflicting OCR data.
4. Consider conditional rules carefully — e.g., if a field isn't mentioned in OCR, check related fields logically.

### Important Validation Rules to remember
- Even if form field names differ from the extracted text, infer mapping based on meaning.
- Normalize value types:
    - "yes", "true", at least 1, "enabled" → **True**
    - "no", "false", 0, "disabled" → **False**
- If images say "must contain uppercase, lowercase, numbers, special characters", all must match.
- If images do not specify something, mark that field as **inconclusive**.
- If the extracted text has **conflicting information**, clearly explain which rule you trusted.

### Output Instructions:
- Output must be a STRICT JSON object.
- Do NOT wrap JSON in triple backticks or Markdown.
- Follow this exact schema:

{json.dumps(example_output, indent=2)}

- The "status" must be one of: "compliant", "not compliant", or "inconclusive".
- The "message" must contain a clear explanation for your decision.
- Include OCR text in "ocr_text" with the extracted raw content.

"""

        # Call Ollama LLM
        response = self.llm.analyze(prompt)

        # Validate Ollama response
        if not isinstance(response, dict):
            return {
                "status": "inconclusive",
                "message": "LLM returned unexpected format",
                "details": {"raw": str(response)}
            }

        # Attach OCR metadata
        if "ocr_text" not in response:
            response["ocr_text"] = {
                "engine": "tesseract",
                "language": "en",
                "raw_text": extracted_text.strip()
            }

        return response
