"""Evaluate question-only BM25 retrieval on the first ten FetaTab records."""
import json, math, os, re, sys
from collections import Counter
from html import escape
from pathlib import Path
from statistics import mean
from types import SimpleNamespace
import pymupdf

os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0, str(Path("MDocAgent-main").resolve()))
from mydatasets.base_dataset import BaseDataset

root = Path("FetaTab")
data = json.loads(Path("feta.json").read_text(encoding="utf8"))
samples = data[:10]
docs = list(dict.fromkeys(s["doc_id"] for s in samples))
cfg = SimpleNamespace(document_path="FetaTab/documents", extract_path="FetaTab/pages",
    max_page=1000, max_character_per_page=100000, question_key="question",
    use_mix=False, top_k=4, r_text_key="text_ids", r_image_key="image_ids")
ds = BaseDataset(cfg)
corpus = {}
for name in docs:
    assert (root/"documents"/name).read_bytes().rstrip().endswith(b"%%EOF"), name
    sample = dict(doc_id=name)
    ds._extract_content(sample, resolution=72)
    pages = ds.load_processed_content(sample)
    with pymupdf.open(root/"documents"/name) as doc:
        assert len(pages) == len(doc) > 0
        for page, source in zip(pages, doc):
            assert page.txt == source.get_text().replace("\n"," ").replace("\r"," ")
            assert Path(page.image_path).stat().st_size
    corpus[name] = pages
    print(name, len(pages))

stop = set("a an and are as at be by did do does for from had has have he her his in is it of on or she that the their they to was were what when where which who with".split())
def words(text):
    return [w for w in re.findall(r"[^\W_]+", text.casefold()) if w not in stop]

def search(question, pages):
    counts = [Counter(words(p.txt)) for p in pages]
    n = len(counts)
    avg = mean(c.total() for c in counts) or 1
    scores = [0.] * n
    for term in sorted(set(words(question))):
        df = sum(term in c for c in counts)
        for i,c in enumerate(counts):
            f = c[term]
            scores[i] += math.log((n+1)/(df+.5))*2.5*f/(f+1.5*(.25+.75*c.total()/avg))
    return sorted(range(n), key=scores.__getitem__, reverse=True)[:4]

results = []
cards = ""
for s in samples:
    pages = corpus[s["doc_id"]]
    ids = search(s["question"], pages)
    q, texts, images = ds.load_sample_retrieval_data(dict(s,text_ids=ids,image_ids=ids))
    assert texts == [pages[i].txt for i in ids] and images == [pages[i].image_path for i in ids]
    target = set(words(s["answer"]))
    def coverage(text):
        return len(target.intersection(words(text)))/len(target)
    scores = [coverage(pages[0].txt),coverage(texts[0]),coverage(" ".join(texts))]
    results.append(dict(s, pages=[i+1 for i in ids], first_page=scores[0], top1=scores[1], top4=scores[2]))
    links = " &nbsp; ".join(f'<a href="{escape(path)}">Page {i+1}</a>' for i,path in zip(ids,images))
    cards += f"""<article><small>{escape(s['doc_id'])} &middot; ID {s['q_uid']}</small>
    <h3>{escape(q)}</h3><p><b>Dataset answer</b> &nbsp; {escape(s['answer'])}</p>
    <p>Ranked evidence &nbsp; {links}</p>Top 1 &nbsp; {scores[1]:.1%} &nbsp; &middot; &nbsp; Top 4 &nbsp; {scores[2]:.1%}</article>"""
metrics = {k:mean(r[k] for r in results) for k in ("first_page","top1","top4")}
total = sum(map(len,corpus.values()))
print(total, metrics)
(root/"results.json").write_text(json.dumps(dict(metrics=metrics,results=results),indent=2),encoding="utf8")
html = f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>FetaTab | Retrieval experiment</title><style>
body{{margin:4% auto;width:min(92%,900px);font:18px/1.55 system-ui;background:#eef5f4;color:#16324a}}
article,section{{background:white;padding:4%;margin:20px 0;border-radius:16px;break-inside:avoid}}
a,small{{color:#086c62;font-weight:bold}}h1,h2,h3{{line-height:1.2}}</style>
<small>MDOCAGENT / LOCAL RETRIEVAL EXPERIMENT</small><h1>FetaTab</h1>
<p>First {len(samples)} of {len(data):,} questions in file order &middot; {len(docs)} PDFs &middot; {total} pages</p>
<section><h2>How much of the reference answer appears in the retrieved text?</h2>
<p>First page only &nbsp; <b>{metrics['first_page']:.1%}</b></p>
<p>BM25 top 1 &nbsp; <b>{metrics['top1']:.1%}</b></p>
<p>BM25 top 4 &nbsp; <b>{metrics['top4']:.1%}</b></p>
The authors' dataset code extracted text and images. Local BM25 searched each assigned PDF using only the question.
We measured the fraction of unique reference words and numbers present after removing common words, then averaged across questions.
More pages can increase overlap by chance. This does not establish answer correctness.
The paper's neural retrieval, agent generation and GPT grading were not run.</section>
<a href="https://huggingface.co/datasets/Lillianwei/Mdocagent-dataset/tree/main/FetaTab">Dataset source</a>
 &middot; <a href="FetaTab/results.json">Raw results</a> &middot; <a href="Results.html">Paper walkthrough</a>
{cards}"""
Path("FetaTab.html").write_text(html,encoding="utf8")
