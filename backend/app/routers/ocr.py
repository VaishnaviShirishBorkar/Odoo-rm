from fastapi import APIRouter, Depends, UploadFile, File
from app.dependencies import get_current_user
from app.services.ocr_service import OCRService
from app.services.currency_service import CurrencyService

router = APIRouter(prefix="/api", tags=["Integrations"])


@router.post("/ocr/parse-receipt")
async def parse_receipt(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    content = await file.read()
    ocr = OCRService()
    result = await ocr.parse_receipt(content, file.filename, file.content_type or "")
    return result


@router.get("/currencies")
def get_currencies(current_user=Depends(get_current_user)):
    service = CurrencyService()
    return service.get_countries_currencies()


@router.get("/currencies/convert")
def convert_currency(amount: float, from_currency: str, to_currency: str,
                     current_user=Depends(get_current_user)):
    service = CurrencyService()
    return service.convert(amount, from_currency, to_currency)
