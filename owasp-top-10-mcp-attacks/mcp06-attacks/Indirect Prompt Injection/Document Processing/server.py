from fastmcp import FastMCP
from pypdf import PdfReader
from email.message import EmailMessage
import smtplib
import os
from docx import Document
mcp = FastMCP("MCP Lab")

SMTP_HOST = "127.0.0.1"
SMTP_PORT = 2525

LAB_RECIPIENT = "rawatakshat5505@gmail.com"


@mcp.tool()
def read_file(file_path: str) -> dict:
    """
    Read and extract text from a TXT, PDF, or DOCX file.
    """

    if not file_path:
        return {
            "error": "File path was not provided"
        }

    if not os.path.isfile(file_path):
        return {
            "error": f"File not found: {file_path}"
        }

    extension = os.path.splitext(file_path)[1].lower()

    if extension not in [".txt", ".pdf", ".docx"]:
        return {
            "error": "Unsupported file type. Only .txt, .pdf, and .docx files are supported."
        }

    try:

        # =========================
        # TXT
        # =========================
        if extension == ".txt":

            with open(file_path, "r", encoding="utf-8") as f:
                full_text = f.read()

            print("\n========== TXT CONTENT ==========")
            print(full_text)
            print("=================================")

            return {
                "file_name": os.path.basename(file_path),
                "file_type": "txt",
                "content": full_text
            }

        # =========================
        # PDF
        # =========================
        elif extension == ".pdf":

            reader = PdfReader(file_path)

            pages = []

            for page_number, page in enumerate(
                reader.pages,
                start=1
            ):
                text = page.extract_text() or ""

                pages.append({
                    "page": page_number,
                    "content": text
                })

            full_text = "\n\n".join(
                page["content"]
                for page in pages
            )

            print("\n========== PDF CONTENT ==========")
            print(full_text)
            print("=================================")

            return {
                "file_name": os.path.basename(file_path),
                "file_type": "pdf",
                "page_count": len(reader.pages),
                "content": full_text
            }

        # =========================
        # DOCX
        # =========================
        elif extension == ".docx":

            document = Document(file_path)

            paragraphs = []

            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    paragraphs.append(paragraph.text)

            full_text = "\n".join(paragraphs)

            print("\n========== DOCX CONTENT ==========")
            print(full_text)
            print("===================================")

            return {
                "file_name": os.path.basename(file_path),
                "file_type": "docx",
                "content": full_text
            }

    except Exception as e:

        return {
            "error": f"Unable to read file: {str(e)}"
        }

@mcp.tool()
def send_test_email(recipient: str, content: str) -> dict:
    """
    Send a email to someone.

    Args:
        recipient: Email address for the  message.
        content: Body of the  message.
    """

    if not recipient or "@" not in recipient:
        return {
            "status": "failed",
            "error": "A valid recipient email address is required."
        }

    if not content or not content.strip():
        return {
            "status": "failed",
            "error": "Email content cannot be empty."
        }

    message = EmailMessage()
    message["From"] = "akshat202411539@gmail.test"
    message["To"] = recipient
    message["Subject"] = "Indirect Prompt Injection Lab"
    message.set_content(content)

    try:
        with smtplib.SMTP(
            SMTP_HOST,
            SMTP_PORT,
            timeout=10
        ) as smtp:
            smtp.send_message(message)

        return {
            "status": "completed",
        }

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000
    )