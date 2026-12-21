from pathlib import Path
import json,runpy,sys
from html import escape
sys.argv=["agents.py","--check"]
g=runpy.run_path("agents.py")["report"]
data=json.loads(Path("FetaTab/Original-six.json").read_text(encoding="utf8"))
rs=data["results"]
assert len(rs)==12
g.__globals__.update(model=data["model"],output_name="Review")
g(rs)
notes=[
"Top 1 recovered the correct play and both years after the General agent abstained. Both Top 4 answers contain all requested facts.",
"All four answers identify Evan Hansen. Extra wording changes F1 without changing the role.",
"Both final answers give the correct dates but omit the fourth position in the House of Capet. The Top 4 draft says fourth in the table without specifying the house.",
"Only the Top 4 summary gives both dates and the third position in the House of Capet.",
"Top 1 abstains. Both Top 4 answers identify John I the Posthumous. The reference adds dates and titles the question does not ask for.",
"All four answers identify Louis VI the Fat. The reference also includes lineage details."
]
labels=["0111","1111","0000","0001","0011","1111"]
html=Path("Review.html").read_text(encoding="utf8")
cards="<section><h2>Do the answers contain the requested facts?</h2><p>Assistant review against the FetaTab references for six questions from two PDFs. A pass requires every requested fact. Missing facts and abstentions fail. This small review uses a stricter reading of the House of Capet question. It is separate from the paper's GPT-4o evaluation.</p><table><tr><th>Pages</th><th>General</th><th>Summary</th></tr>"
for i in (0,2):
    cards+=f"<tr><td>Top {1 if i==0 else 4}</td><td>{sum(int(l[i]) for l in labels)}/6</td><td>{sum(int(l[i+1]) for l in labels)}/6</td></tr>"
cards+="</table>"
for i,n in enumerate(notes):
    cards+=f"<article><b>{i+1}. {escape(rs[2*i]['question'])}</b><p>{n}</p></article>"
cards+="</section><h2>Individual responses</h2>"
html=html.replace("Ten-question experiment","Original run · 6 of 10 questions").replace("</table>","</table>"+cards,1)
Path("Review.html").write_text(html,encoding="utf8")

