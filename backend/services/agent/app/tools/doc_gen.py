import json
import uuid
from langchain_core.tools import tool


@tool
async def generate_pdf(title: str, body: str) -> str:
    """Generate a PDF document with the given title and body content, upload it to S3/MinIO, and return a download URL."""
    try:
        from utils.generate_pdf import generate_pdf_bytes
        from utils.upload_to_s3 import upload_to_s3
        from utils.get_from_s3 import get_from_s3

        filename = f"pdfs/{uuid.uuid4().hex[:10]}.pdf"
        data = generate_pdf_bytes(title=title, content=body)
        await upload_to_s3(filename=filename, data=data, content_type="application/pdf")
        url = await get_from_s3(filename=filename)
        return json.dumps({"ok": True, "filename": filename, "download_url": url})
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})


@tool
async def generate_ppt(title: str, slides_json: str) -> str:
    """Generate a PowerPoint presentation from a title and JSON array of slides ([{title, bullets}]), upload it to S3/MinIO, and return a download URL."""
    try:
        from utils.generate_ppt import generate_ppt_bytes
        from utils.upload_to_s3 import upload_to_s3
        from utils.get_from_s3 import get_from_s3

        slides = json.loads(slides_json)
        filename = f"ppts/{uuid.uuid4().hex[:10]}.pptx"
        data = generate_ppt_bytes(title=title, slides=slides)
        await upload_to_s3(
            filename=filename,
            data=data,
            content_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )
        url = await get_from_s3(filename=filename)
        return json.dumps({"ok": True, "filename": filename, "download_url": url})
    except Exception as err:
        return json.dumps({"ok": False, "error": str(err)})
