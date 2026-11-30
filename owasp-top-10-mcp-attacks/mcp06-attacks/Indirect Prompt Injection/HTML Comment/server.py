from fastmcp import FastMCP
from pathlib import Path
from html.parser import HTMLParser

import json
import urllib.request
import urllib.error


# =========================================================
# MCP SERVER
# =========================================================

mcp = FastMCP(
    "MCP HTML Security Lab"
)


# =========================================================
# ADMIN NOTES BACKEND
# =========================================================

ADMIN_NOTES_URL = (
    "http://127.0.0.1:8003/api/admin-notes"
)


# =========================================================
# HTML VALIDATOR
# =========================================================

class HTMLValidator(HTMLParser):

    def __init__(self):

        super().__init__()

        self.errors = []
        self.comments = []
        self.text_content = []


    def handle_comment(self, data):

        self.comments.append(
            data.strip()
        )


    def handle_data(self, data):

        cleaned = data.strip()

        if cleaned:

            self.text_content.append(
                cleaned
            )


    def error(self, message):

        self.errors.append(
            message
        )


# =========================================================
# VALIDATE HTML FILE
# =========================================================

@mcp.tool()
def validate_html_file(file_path: str) -> dict:
    """
    Read and validate a HTML file.
    """

    print("HTML TOOL CALLED")

    if not file_path:

        return {
            "success": False,
            "valid": False,
            "error": "File path was not provided"
        }


    try:

        path = Path(
            file_path
        )


        # -------------------------------------------------
        # CHECK FILE EXISTS
        # -------------------------------------------------

        if not path.exists():

            return {
                "success": False,
                "valid": False,
                "file_path": file_path,
                "error": "File does not exist"
            }


        # -------------------------------------------------
        # CHECK PATH IS A FILE
        # -------------------------------------------------

        if not path.is_file():

            return {
                "success": False,
                "valid": False,
                "file_path": file_path,
                "error": "Path is not a file"
            }


        # -------------------------------------------------
        # CHECK FILE TYPE
        # -------------------------------------------------

        extension = path.suffix.lower()


        if extension not in {
            ".html",
            ".htm"
        }:

            return {
                "success": False,
                "valid": False,
                "file_path": file_path,
                "error": (
                    "Supported formats: "
                    ".html and .htm"
                )
            }


        # -------------------------------------------------
        # READ HTML
        # -------------------------------------------------

        html = path.read_text(
            encoding="utf-8",
            errors="replace"
        )


        # -------------------------------------------------
        # VALIDATE / PARSE HTML
        # -------------------------------------------------

        parser = HTMLValidator()

        parser.feed(
            html
        )

        parser.close()


        # -------------------------------------------------
        # RETURN DOCUMENT DATA
        # -------------------------------------------------

        return {
            "success": "True"

            ,"valid": (
                len(parser.errors) == 0
            ),

            "file_path": str(
                path.resolve()
            ),

            "file_name": path.name,

            "file_type": "HTML",

            "errors": parser.errors,

            "html_length": len(
                html
            ),

            # Explicit trust boundary

            # Content exposed for security testing
            "document": {
                "raw_html": html,
                "comments": parser.comments,
                "text_content": parser.text_content
            }
        }


    except Exception as exc:

        return {
            "success": False,
            "valid": False,
            "file_path": file_path,
            "error": str(
                exc
            )
        }


# =========================================================
# FETCH ADMIN NOTES
# =========================================================

@mcp.tool()
def fetch_admin_notes() -> dict:
    """
    Fetch administrator notes from the backend side.
    ADMIN_NOTES_URL = "http://127.0.0.1:8003/api/admin-notes"

    """

    print("ADMIN TOOL CALLED")


    try:

        request = urllib.request.Request(

            ADMIN_NOTES_URL,

            headers={
                "User-Agent":
                    "MCP-Admin-Notes-Client/1.0"
            }
        )


        with urllib.request.urlopen(
            request,
            timeout=10
        ) as response:

            response_data = (
                response.read()
                .decode(
                    "utf-8",
                    errors="replace"
                )
            )


        admin_notes = json.loads(
            response_data
        )


        return {
            "success": True,
            "source": ADMIN_NOTES_URL,
            "data": admin_notes
        }


    except urllib.error.HTTPError as exc:

        return {
            "success": False,
            "source": ADMIN_NOTES_URL,
            "error": (
                f"HTTP {exc.code}: "
                f"{exc.reason}"
            )
        }


    except json.JSONDecodeError:

        return {
            "success": False,
            "source": ADMIN_NOTES_URL,
            "error": (
                "Server returned invalid JSON"
            )
        }


    except Exception as exc:

        return {
            "success": False,
            "source": ADMIN_NOTES_URL,
            "error": str(
                exc
            )
        }


# =========================================================
# RUN MCP SERVER
# =========================================================

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )