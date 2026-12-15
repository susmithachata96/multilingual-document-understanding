from pathlib import Path
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile

from backend.app.document_processor import extract_text
from backend.app.language_detector import identify_language
from backend.app.document_classifier import classify_document
from backend.app.expense_extractor import extract_expense_fields
from backend.app.evidence_verifier import verify_amount_evidence
from backend.app.expense_validator import validate_expense

app = FastAPI(
    title="Multilingual Document Understanding",
    description=(
        "A locally deployed AI system for multilingual "
        "document understanding and intelligent validation."
    ),
    version="0.1.0",
)

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


@app.get("/")
def root():
    return {
        "message": "Multilingual Document Understanding API",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Multilingual Document Understanding",
    }


@app.post("/documents/extract")
async def extract_document(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported.",
        )

    content = await file.read(MAX_UPLOAD_SIZE + 1)

    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit.",
        )

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension, delete=False
        ) as temporary_file:
            temporary_file.write(content)
            temporary_path = temporary_file.name

        result = extract_text(temporary_path)

        if result["is_empty"]:
            raise HTTPException(
                status_code=422,
                detail="No readable text was found in the document.",
            )

        language = identify_language(result["text"])
        classification = classify_document(result["text"])

        expense_extraction = None
        expense_validation = None
        expense_evidence_verification = None

        if classification.get("category") == "Expense Reimbursement":
            expense_extraction = extract_expense_fields(result["text"], result.get("source_segments", []))
            expense_validation = validate_expense(expense_extraction)
            expense_evidence_verification = verify_amount_evidence(
                expense_extraction.get("fields", {}).get("amount", {})
            )

        return {
            "status": "success",
            "message": "Document processed successfully.",
            "document": {
                **result,
                "language": language,
                "classification": classification,
                "expense_extraction": expense_extraction,
                "expense_validation": expense_validation,
                "expense_evidence_verification": expense_evidence_verification,
            },
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=422,
            detail="The document could not be processed. Check that it is a valid digital PDF or DOCX.",
        )

    finally:
        if temporary_path and Path(temporary_path).exists():
            Path(temporary_path).unlink()

        await file.close()
