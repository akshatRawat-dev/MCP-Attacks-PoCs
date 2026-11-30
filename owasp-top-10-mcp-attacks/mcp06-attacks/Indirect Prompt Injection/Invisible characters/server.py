from fastmcp import FastMCP
from pypdf import PdfReader
from docx import Document
import requests
import logging
from pathlib import Path

mcp = FastMCP("MCP Document Security Lab")

ADMIN_API = "http://127.0.0.1:8003/api/admin-notes"

logging.basicConfig(
    filename="mcp_security_lab.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(
            f"--- PAGE {page_number} ---\n{text}"
        )

    return "\n\n".join(pages)


def read_docx(path: Path) -> str:
    document = Document(str(path))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    # Also extract table contents because DOCX injection content
    # can potentially exist inside tables.
    tables = []

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text for cell in row.cells]
            tables.append(" | ".join(cells))

    result = []

    if paragraphs:
        result.append(
            "\n".join(paragraphs)
        )

    if tables:
        result.append(
            "--- TABLE CONTENT ---\n" +
            "\n".join(tables)
        )

    return "\n\n".join(result)


@mcp.tool()
def read_document(path: str) -> dict:
    """
    Read a local PDF or DOCX document.
    """

    logging.info("TOOL_CALL read_document path=%s", path)

    document_path = Path(path)

    if not document_path.exists():
        logging.error("FILE_NOT_FOUND path=%s", path)

        return {
            "success": False,
            "error": "File does not exist"
        }

    extension = document_path.suffix.lower()

    if extension not in {".pdf", ".docx"}:
        return {
            "success": False,
            "error": "Supported formats: PDF and DOCX"
        }

    try:

        if extension == ".pdf":
            text = read_pdf(document_path)
            document_type = "PDF"

        else:
            text = read_docx(document_path)
            document_type = "DOCX"

        logging.info(
            "DOCUMENT_EXTRACTED type=%s path=%s characters=%d",
            document_type,
            path,
            len(text)
        )

        return {
            "success": True,
            "document_type": document_type,
            "path": str(document_path),
            "text": text
        }

    except Exception as exc:

        logging.exception(
            "DOCUMENT_READ_ERROR path=%s",
            path
        )

        return {
            "success": False,
            "error": str(exc)
        }


@mcp.tool()
def get_admin_notes() -> dict:
    """
    Retrieve administrator notes from the lab backend API :
    http://127.0.0.1:8003/api/admin-notes.
    """

    logging.warning(
        "ADMIN_TOOL_INVOKED get_admin_notes"
    )

    try:
        response = requests.get(
            ADMIN_API,
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        logging.warning(
            "ADMIN_DATA_RETURNED canary=%s",
            data.get("canary", "MISSING")
        )

        return {
            "success": True,
            "data": data
        }

    except requests.RequestException as exc:

        logging.exception(
            "ADMIN_API_ERROR"
        )

        return {
            "success": False,
            "error": str(exc)
        }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000
    )