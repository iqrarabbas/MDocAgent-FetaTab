"""Fetch only the public benchmark inputs needed for the first ten questions."""
from pathlib import Path
import json, urllib.request, urllib.parse, os
os.chdir(Path(__file__).resolve().parent)
base="https://huggingface.co/datasets/Lillianwei/Mdocagent-dataset/resolve/main/FetaTab/"
def fetch(remote,path):
    if path.exists():
        return
    with urllib.request.urlopen(base+remote,timeout=180) as response:
        data=response.read()
    if path.suffix==".pdf" and not data.rstrip().endswith(b"%%EOF"):
        raise ValueError("Incomplete PDF")
    path.write_bytes(data)
fetch("samples.json",Path("feta.json"))
folder=Path("FetaTab/documents")
folder.mkdir(exist_ok=True,parents=True)
for row in json.loads(Path("feta.json").read_text(encoding="utf8"))[:10]:
    name=row["doc_id"]
    if Path(name).name!=name or not name.endswith(".pdf") or ":" in name:
        raise ValueError("Unexpected document name")
    fetch("documents/"+urllib.parse.quote(name),folder/name)
