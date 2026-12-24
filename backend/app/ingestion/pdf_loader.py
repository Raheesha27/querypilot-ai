import pymupdf

def extract_pages(data: bytes):
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        return [
            {"page": number, "text": page.get_text().strip()}
            for number, page in enumerate(doc, start=1)
        ]