"""Run with runtime/python.exe -X utf8 demo.py from this directory."""
import os, sys, re, json
from pathlib import Path
from types import SimpleNamespace
from html import escape
import pymupdf

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root / "MDocAgent-main"))
from mydatasets.base_dataset import BaseDataset

pdf = "MDocAgent.pdf"
with pymupdf.open(pdf) as doc:
    count = len(doc)
cfg = SimpleNamespace(document_path=".", extract_path="pages", max_page=count,
                      max_character_per_page=100000, question_key="question",
                      use_mix=False, top_k=1, r_image_key="images", r_text_key="texts")
from collections import Counter
from math import log
from tempfile import TemporaryDirectory
from PIL import Image
from datetime import datetime

cfg.sample_path = "./sample.json"
cfg.sample_with_retrieval_path = "./ranked.json"
cfg.r_text_key, cfg.r_image_key = "text_ids", "image_ids"
cfg.top_k = 4
dataset = BaseDataset(cfg)
sample = dict(doc_id=pdf)
dataset.dump_data([sample], use_retreival=False)
# The original extractor skips existing files. Always start in an empty folder.
with TemporaryDirectory(dir=".") as work:
    cfg.extract_path = work
    cfg.sample_with_retrieval_path = work + "/unused.json"
    dataset.extract_content()
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc):
            prefix = Path(work) / f"MDocAgent_{i}"
            assert prefix.with_suffix(".txt").read_text(encoding="utf8") == page.get_text("text")
            with Image.open(prefix.with_suffix(".png")) as im:
                assert im.convert("RGB").tobytes() == page.get_pixmap(dpi=144).samples
    Path("pages").mkdir(exist_ok=True)
    for file in Path(work).iterdir():
        file.replace(Path("pages") / file.name)
cfg.extract_path = "pages"
cfg.sample_with_retrieval_path = "./ranked.json"
pages = dataset.load_processed_content(sample)
images = [page.image_path for page in pages]
texts = [dataset.TEXT_FILE("MDocAgent", i) for i in range(count)]
assert len(pages) == count
print(count, "pages verified against PDF (text and RGB pixels)")
# Reference page labels are used only for scoring, after ranking.
tests = [
    ("Which NVIDIA GPUs were used for the experiments?", 5),
    ("How does multi-modal context retrieval work in Algorithm 1?", 4),
    ("How does the summarizing agent perform answer synthesis?", 5),
    ("Where does Table 1 compare MDocAgent with RAG methods?", 6),
    ("Which baseline models were developed by Alibaba?", 12),
    ("Where is the survey comparing foreign born Latinos and cellphone interviews?", 8),
    ("What degree does Lebour have?", 16),
    ("Where does Table 5 compare evidence sources on LongDocURL?", 13),
    ("Which backbone LVLMs are compared in Table 6?", 15),
    ("Where is the overview of the five stages of MDocAgent?", 3),
]
def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())
counts = [Counter(tokens(p.txt)) for p in pages]
avg = sum(c.total() for c in counts)/count
def rank(question):
    scores = [0.] * count
    for word in sorted(set(tokens(question))):
        df = sum(word in c for c in counts)
        idf = log(1 + (count-df+.5)/(df+.5))
        for i,c in enumerate(counts):
            f = c[word]
            scores[i] += idf * f * 2.5 / (f + 1.5*(.25+.75*c.total()/avg))
    return sorted(range(count), key=scores.__getitem__, reverse=True)[:4]

ranked = []
baseline = []
for question, target in tests:
    ids = rank(question)
    baseline.append([i+1 for i in ids])
    # Explicit numbered references can be resolved from the actual captions.
    ref = re.search(r"\b(Table|Algorithm|Figure) (\d+)\b", question, re.I)
    if ref:
        pattern = re.compile(r"^" + re.escape(ref[0]) + r"(?:\. | [A-Z])", re.M)
        captions = [i for i,path in enumerate(texts)
                    if pattern.search(Path(path).read_text(encoding="utf8"))]
        ids = list(dict.fromkeys(captions + ids))[:4]
    ranked.append(dict(sample, question=question, text_ids=ids, image_ids=ids))
dataset.dump_data(ranked)
loaded = dataset.load_retrieval_data()
records, cards = [], ""
for item, (question, target) in zip(loaded, tests, strict=True):
    ids = item["text_ids"]
    assert item["question"] == question and len(set(ids)) == 4
    assert item["texts"] == [pages[i].txt for i in ids]
    assert item["images"] == [images[i] for i in ids]
    found = [i+1 for i in ids]
    records.append(dict(question=question, reference=target, retrieved=found))
    links = " &middot; ".join(f'<a href="{images[i]}">{i+1}</a>' for i in ids)
    outcome = f"Rank {found.index(target)+1}" if target in found else "Outside top 4"
    cards += f"<tr><td>{escape(question)}</td><td>{target}</td><td>{links}</td><td>{outcome}</td></tr>"
    print(target, found, outcome)
hits = [sum(r["reference"] in r["retrieved"][:k] for r in records) for k in (1,4)]
plain = [sum(r["reference"] in b[:k] for r,b in zip(records,baseline)) for k in (1,4)]
for r,b in zip(records,baseline):
    r["bm25_only"] = b
print("Page hits at 1 and 4:", hits)
table = Path(texts[5]).read_text(encoding="utf8").split("Table 2.")[0].splitlines()
names = table[2:7]
rows = [list(map(float, table[i+1:i+7])) for i, line in enumerate(table)
        if line == "MDocAgent (Ours)"]
assert len(rows) == 2
means = [sum(row[:5])/5 for row in rows]
print("Calculated means", means, "Published averages", [row[5] for row in rows])
chart = ""
for label, v1, v4 in zip(names + ["Average"], *rows):
    chart += f'<p><b>{label}</b>'
    for k, v, color in [(1,v1,"#436194"),(4,v4,"#096958")]:
        chart += f'<br>Top {k} <span style="display:inline-block;background:{color};width:{v*72}%">&nbsp;</span> {v:.1%}'
    chart += "</p>"
Path("run.json").write_text(json.dumps(dict(pages=count, samples=records, page_hits=hits, bm25_hits=plain, run_time=datetime.now().isoformat(),
    published_table_1=dict(columns=names+["Average"],top1=rows[0],top4=rows[1]),calculated_means=means),indent=2),encoding="utf8")
header = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<style>table{width:100%;border-collapse:collapse;font-size:16px}td,th{text-align:left;padding:10px;border-bottom:1px solid #ddd}td:nth-child(3){white-space:nowrap}</style><title>MDocAgent | Paper walkthrough</title><style>
body{font:18px/1.55 system-ui;color:#153143;background:#f2f6f5;margin:5% auto;width:min(92%,1000px)}
h1,h2,h3{line-height:1.15}h1{font-size:clamp(36px,6vw,64px);margin:.35em 0}small,a{color:#096958;font-weight:700}
article,section{background:white;border-radius:16px;margin:22px 0;padding:4%;break-inside:avoid}
article{display:grid;grid-template-columns:3fr 2fr;gap:5%}img{width:100%;box-shadow:0 3px 16px #1232}
blockquote{margin:24px 0;padding-left:16px;border-left:3px solid #209681;font:17px/1.55 Georgia}
@media(max-width:650px){article{display:block}img{margin-top:24px}}</style>"""
Path("Results.html").write_text(header + f"""
<small>PAI ASSIGNMENT &nbsp; / &nbsp; LOCAL DEMONSTRATION</small>
<h1>How MDocAgent reads a paper</h1>
<p><a href="FetaTab.html">Open the FetaTab dataset experiment</a></p>
<p>The system looks for relevant pages, gives text and images to specialist agents,
then combines their answers. This demo shows how the evidence reaches those agents.</p>
<section><small>MEASURED ON THIS COMPUTER</small>
<h2>{count} PDF pages · {len(texts)} text files · {len(images)} images</h2>
<p>The authors’ <a href="MDocAgent-main/mydatasets/base_dataset.py">BaseDataset code</a>
processed <a href="{pdf}">MDocAgent.pdf</a> at 144 dpi. Every extracted text file and every image pixel matched a fresh rendering of the source PDF.
The authors&#8217; data loader returned all 40 expected text and image pairs.</p>
<h2>Did the search find the reference page?</h2>
<p><b>First result &nbsp; {hits[0]}/10 &nbsp; &middot; &nbsp; First four results &nbsp; {hits[1]}/10</b></p>
<p>We wrote ten questions about this PDF and chose one reference page for each.
BM25 ranks pages using the words in each question, their frequency and page length.
BM25 alone found the reference page first {plain[0]}/10 times and within four results {plain[1]}/10 times.
After seeing the misses, we added a rule that puts matching numbered captions first.
The rankings below include this rule on the same ten questions. This is a development test.
The same page numbers select the images. Other pages may also be relevant.
These scores measure page retrieval on this small example. No AI answers were generated or graded.</p>
<details open><summary>Inspect the rankings &middot; click any result to see its page</summary>
<div style="overflow:auto"><table><tr><th>Question</th><th>Reference</th><th>Retrieved pages</th><th>Match</th></tr>{cards}</table></div></details></section>
<section><small>PUBLISHED ACCURACY · TABLE 1 · <a href="pages/MDocAgent_5.png">PAGE 6</a></small>
<h2>More evidence raised average accuracy from {rows[0][-1]:.1%} to {rows[1][-1]:.1%}</h2>
<p>Top 1 uses the highest-ranked result per retrieval method. Top 4 uses four.
The difference is {(rows[1][-1]-rows[0][-1])*100:.1f} percentage points.
This script read the authors’ scores from the PDF and checked both averages.</p>
<p><b>Arithmetic check.</b> Averaging the five displayed scores gives {means[0]:.2%} for Top 1
and {means[1]:.2%} for Top 4. The first rounds to the published average.
The second differs from the printed {rows[1][-1]:.1%}. The chart preserves the printed values.</p>
{chart}
<p>The authors used four NVIDIA H100 GPUs, ColBERTv2 and ColPali retrieval,
Llama and Qwen models, and GPT-4o grading. The local demo skips those stages.
See <a href="pages/MDocAgent_4.png">Algorithm 2 and experiment setup</a>.</p></section>
<p><a href="run.json">Run data</a> · <a href="https://github.com/aiming-lab/MDocAgent">Authors’ repository</a></p>""",encoding="utf8")

