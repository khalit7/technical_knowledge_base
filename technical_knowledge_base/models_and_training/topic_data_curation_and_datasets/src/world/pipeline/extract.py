"""Stage 2, extraction: from a page's HTML to its main text.

The pool's text is Common Crawl's own extraction (the WET files): every text node of the page, menus and
footers included. For a subset of WARCs we also extract the HTML ourselves with trafilatura, with FineWeb's
settings (favour precision, 1 second per page), which keeps the main text and drops the boilerplate.
A document with no text left is removed."""
from trafilatura import extract as trafilatura_extract
from resiliparse.parse.encoding import bytes_to_str, detect_encoding


def html_to_text(body: bytes) -> str:
    """FineWeb's extraction (datatrove's Trafilatura step without its 1 s timeout thread)."""
    html = bytes_to_str(body, detect_encoding(body))
    text = trafilatura_extract(html, favor_precision=True, include_comments=False, deduplicate=True)
    return text or ""


def extract_filter(text):
    return (True, "") if text.strip() else (False, "no text extracted")
