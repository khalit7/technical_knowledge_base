"""Step 2b. Docling with its default pipeline (layout model, table model, OCR where a page is a picture), one page at a time. DEV=cpu (4 threads; writes read/docling_<version>.json) or DEV=cuda (the clock only: the first 30 test pages, read/docling_<version>_gpuclock.json)."""
import os, time, logging
from common import *
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, AcceleratorOptions
logging.basicConfig(level=logging.WARNING)
DEV = os.environ.get('DEV', 'cpu'); o = PdfPipelineOptions(); o.accelerator_options = AcceleratorOptions(num_threads=4, device=DEV); print(o.ocr_options, o.table_structure_options, o.layout_options)
c = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=o)}); P = load('pages.json'); P = P if DEV == 'cpu' else [p for p in P if p['set'] == 'test'][:30]; c.convert(path(f'pdf/digital/{P[0]["id"]}.pdf')); c.convert(path(f'pdf/scan/{P[0]["id"]}.pdf'))
for v in VERSIONS:
    out = {}
    for i, p in enumerate(P):
        t = time.perf_counter(); d = c.convert(path(f'pdf/{v}/{p["id"]}.pdf')).document; s = time.perf_counter() - t
        items = []
        for it, _ in d.iterate_items():
            pr = getattr(it, 'prov', None)
            if pr: b = pr[0].bbox.to_top_left_origin(d.pages[pr[0].page_no].size.height); items.append([str(getattr(it.label, 'value', it.label)), round(b.l, 1), round(b.t, 1), round(b.r, 1), round(b.b, 1), (getattr(it, 'text', '') or '')[:60]])
        out[p['id']] = {'text': d.export_to_markdown(), 'seconds': s, 'items': items, 'size': [d.pages[1].size.width, d.pages[1].size.height]}
        if i % 40 == 0: print(v, i, round(s, 2), flush=True)
    save(f'read/docling_{v}{"" if DEV == "cpu" else "_gpuclock"}.json', out); print(v, 'median seconds', sorted(x['seconds'] for x in out.values())[len(out) // 2])
