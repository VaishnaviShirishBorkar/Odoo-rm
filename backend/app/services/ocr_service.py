import asyncio
import io
import os
import re
import shutil
import tempfile
import zipfile

from app.config import get_settings

settings = get_settings()

SUPPORTED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/gif", "image/bmp", "image/tiff"}
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf", ".zip"}


class OCRService:
    def __init__(self):
        self.api_key = settings.OCR_API_KEY
        self.language = settings.OCR_LANGUAGE
        self.output_format = settings.OCR_OUTPUT_FORMAT

    async def parse_receipt(self, file_content: bytes, filename: str, content_type: str = "") -> dict:
        """Parse receipt using Sarvam document intelligence. Supports PDF, PNG, JPG, ZIP."""
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if ext == "zip":
            return await self._parse_zip(file_content)

        return await self._call_ocr(file_content, filename)

    async def _call_ocr(self, file_content: bytes, filename: str) -> dict:
        try:
            all_text, pages = await asyncio.to_thread(self._run_sarvam_job, file_content, filename)

            if not all_text.strip():
                return {"success": False, "error": "No text detected in the document"}

            extracted = self._extract_fields(all_text)
            extracted["raw_text"] = all_text
            extracted["success"] = True
            extracted["pages"] = pages
            return extracted
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _run_sarvam_job(self, file_content: bytes, filename: str):
        if not self.api_key:
            raise RuntimeError("OCR_API_KEY is not configured")

        try:
            from sarvamai import SarvamAI
        except ImportError as exc:
            raise RuntimeError("Sarvam AI SDK is not installed. Add 'sarvamai' to backend dependencies.") from exc

        suffix = os.path.splitext(filename)[1] or ".bin"
        temp_path = None
        output_dir = None

        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                temp_file.write(file_content)
                temp_path = temp_file.name

            client = SarvamAI(api_subscription_key=self.api_key)
            job = client.document_intelligence.create_job(
                language=self.language,
                output_format=self.output_format,
            )

            job.upload_file(temp_path)
            job.start()
            status = job.wait_until_complete()

            job_state = getattr(status, "job_state", None)
            if job_state and str(job_state).lower() not in {"completed", "succeeded", "success"}:
                raise RuntimeError(f"Sarvam OCR job failed with state: {job_state}")

            output_dir = tempfile.mkdtemp(prefix="sarvam_ocr_")
            output_zip_path = os.path.join(output_dir, "output.zip")
            job.download_output(output_zip_path)

            text, pages = self._read_sarvam_output(output_zip_path)
            if not pages:
                metrics = job.get_page_metrics()
                if isinstance(metrics, list):
                    pages = len(metrics)
                elif isinstance(metrics, dict):
                    pages = metrics.get("total_pages") or metrics.get("pages") or 1
                else:
                    pages = 1

            return text, pages or 1
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
            if output_dir and os.path.isdir(output_dir):
                shutil.rmtree(output_dir, ignore_errors=True)

    def _read_sarvam_output(self, output_zip_path: str):
        texts = []
        pages = 0

        with zipfile.ZipFile(output_zip_path) as zf:
            for name in zf.namelist():
                if name.endswith("/") or name.startswith("__") or name.startswith("."):
                    continue

                lower_name = name.lower()
                if lower_name.endswith((".md", ".txt", ".json")):
                    content = zf.read(name).decode("utf-8", errors="ignore")
                    if content.strip():
                        texts.append(content)

                if "page" in lower_name:
                    pages += 1

        return "\n".join(texts).strip(), pages

    async def _parse_zip(self, zip_content: bytes) -> dict:
        """Extract images/PDFs from a flat ZIP archive and parse each."""
        try:
            results = []
            combined_text = ""

            with zipfile.ZipFile(io.BytesIO(zip_content)) as zf:
                for name in zf.namelist():
                    if name.endswith("/") or name.startswith("__") or name.startswith("."):
                        continue

                    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
                    if ext not in ("png", "jpg", "jpeg", "pdf"):
                        continue

                    file_data = zf.read(name)
                    result = await self._call_ocr(file_data, name)
                    results.append({"file": name, "result": result})

                    if result.get("success") and result.get("raw_text"):
                        combined_text += result["raw_text"] + "\n"

            if not results:
                return {"success": False, "error": "No supported files found in ZIP (expected PNG, JPG, or PDF)"}

            extracted = self._extract_fields(combined_text)
            extracted["raw_text"] = combined_text
            extracted["success"] = True
            extracted["files_processed"] = len(results)
            extracted["file_results"] = results

            return extracted
        except zipfile.BadZipFile:
            return {"success": False, "error": "Invalid ZIP file"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _extract_fields(self, text: str) -> dict:
        result = {"amount": None, "date": None, "merchant": None, "currency": None}

        amount_patterns = [
            r"(?:total|amount|sum|grand\s*total|net\s*amount|balance\s*due)[\s:]*[$EURGBPINRJPYRs\.\u20b9]?\s*([\d,]+\.?\d*)",
            r"[\u20b9$\u20ac\u00a3]\s*([\d,]+\.?\d*)",
            r"([\d,]+\.?\d*)\s*(?:USD|EUR|GBP|INR|JPY|AUD|CAD)",
        ]
        for pattern in amount_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(",", "")
                try:
                    result["amount"] = float(amount_str)
                    break
                except ValueError:
                    continue

        currency_map = {"$": "USD", "\u20ac": "EUR", "\u00a3": "GBP", "\u20b9": "INR", "\u00a5": "JPY"}
        for symbol, code in currency_map.items():
            if symbol in text:
                result["currency"] = code
                break

        currency_match = re.search(r"\b(USD|EUR|GBP|INR|JPY|AUD|CAD|SGD|CHF|AED)\b", text, re.IGNORECASE)
        if currency_match:
            result["currency"] = currency_match.group(1).upper()

        date_patterns = [
            r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"(\d{4}[/-]\d{1,2}[/-]\d{1,2})",
            r"(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{2,4})",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result["date"] = match.group(1)
                break

        lines = [line.strip(" -:#*\t") for line in text.split("\n") if line.strip() and len(line.strip()) > 2]
        for line in lines:
            if not re.search(r"\b(invoice|receipt|tax|total|date)\b", line, re.IGNORECASE):
                result["merchant"] = line[:100]
                break
        if not result["merchant"] and lines:
            result["merchant"] = lines[0][:100]

        return result
