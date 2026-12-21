import pymupdf as f,json,statistics as st,html,re
from pathlib import Path
from collections import Counter
r=json.loads(Path("FetaTab/Original-six.json").read_text(encoding="utf8"))["results"]
assert len(r)==12
for x in r:
 for role in ("General","Summary"):
  a,b=[re.findall(r"[^\W_]+",s.casefold()) for s in (x["trace"][role],x["answer"])]
  assert x["scores"][role]==[int(a==b),2*sum((Counter(a)&Counter(b)).values())/(len(a)+len(b))]
def vals(i):
 return [100*x["scores"][role][1] for x in r[i*2:i*2+2] for role in ("General","Summary")]
m=[st.mean(v) for v in zip(*(vals(i) for i in range(6)))]
import base64
doc=f.open()
ink=(.13,.16,.18); rust=(.61,.22,.12); gray=(.31,.35,.36); light=(.93,.93,.91)
fonts=[f.Font(fontfile='C:/Windows/Fonts/'+name+'.ttf') for name in ('georgia','georgiab','calibri','calibrib','georgiai')]
web=['''<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width"><title>Reading tables with MDocAgent</title>
<style>body{max-width:720px;margin:4% auto;padding:0 4%;font:17px/1.6 Georgia;color:#21292e}h1{line-height:1.18;font-size:36px}small,figcaption{font:15px/1.4 Calibri,Arial;color:#555}h2{font-size:21px;color:#96351d}section+section{break-before:page;margin-top:4em}table{font:16px Calibri,Arial;width:100%;border-collapse:collapse}td,th{text-align:right;padding:7px;border-bottom:1px solid #ddd}td:first-child,th:first-child{text-align:left}tr:last-child{font-weight:bold;background:#f2f1ee}img{width:100%}a{color:#96351d}</style>''']
def put(x,y,t,size=11,font=0,color=ink,right=False):
 w=fonts[font].text_length(t,fontsize=size)
 if right:x-=w
 assert x>=40 and x+w<555,t
 p.insert_text((x,y),t,fontname='F'+str(font),fontsize=size,color=color)
def rule(y):
 p.draw_line((52,y),(543,y),color=(.78,.78,.75),width=.6)
def page(title,tag):
 global p,y
 p=doc.new_page(width=595,height=842)
 for i,font in enumerate(fonts):p.insert_font(fontname='F'+str(i),fontbuffer=font.buffer)
 put(52,44,'PAI   /   Research report',11,3,rust)
 put(543,44,'21 December 2026',10,2,gray,True);rule(54)
 put(52,97,title,25,1);put(52,123,tag,12,4,gray)
 rule(785);put(52,804,'MDocAgent   /   FetaTab',10,2,gray);put(543,804,str(len(doc)),11,3,rust,True)
 y=156
 web.append(f'<section><small>PAI Research report &nbsp; · &nbsp; 21 December 2026</small><h1>{title}</h1><i>{tag}</i>')
def para(t,size=11.3,font=0):
 global y
 line=''
 for w in t.split()+[None]:
  if w is None or fonts[font].text_length(line+' '+w,fontsize=size)>488:
   put(52,y,line,size,font,gray if font==2 else ink);y+=size*1.46;line=''
  if w:line=(line+' '+w).strip()
 y+=8
 web.append('<p>'+html.escape(t)+'</p>')
def h(t):
 global y
 y+=9;put(52,y,t,14,1,rust);y+=24;web.append('<h2>'+t+'</h2>')
def table(rows,cols):
 global y
 web.append('<table>')
 for i,row in enumerate(rows):
  if i==len(rows)-1:p.draw_rect((52,y-14,543,y+7),fill=light,color=None)
  for j,t in enumerate(row):put(cols[j],y,t,11.4,3 if i in (0,len(rows)-1) else 2,ink,j>0)
  rule(y+7);y+=23;web.append('<tr>'+''.join('<td>'+t+'</td>' for t in row)+'</tr>')
 web.append('</table>');y+=10
def end():
 print(len(doc),y);assert y<803
 web.append('</section>')
page('Reading tables with MDocAgent','A small-scale study of how five AI roles answer questions about PDFs')
para('“When and in what play did Platt appear at the Music Box Theatre?”')
para('The first answer we got was “Insufficient evidence.” The model had the right page, but the play title sat in a cell shared by two rows. To answer the question, the reader had to connect the right theatre with the year on the left.')
src=f.open('FetaTab/documents/Ben Platt (actor).pdf')
png=src[3].get_pixmap(clip=f.Rect(37,289,575,369),dpi=216).tobytes()
p.insert_image(f.Rect(52,y-6,543,y+67),stream=png)
web.append('<img alt="Theatre credits showing both venues" src="data:image/png;base64,'+base64.b64encode(png).decode()+'">')
y+=82
para('Figure 1. Theatre credits from Ben Platt (actor), page 4 of the FetaTab PDF. The last two rows list different venues for the same play.',10.3,2)
para('When we asked the model to check its draft, it pointed to the theatre credits. The text and image agents both identified Dear Evan Hansen, and the final answer gave the correct years, 2016–2017. All five steps used evidence from the same page.')
h('What we wanted to find out')
para('Would this second look help on other questions? We compared the first answer with the final one, first using a single page and then using four. That let us see when a better answer came from reviewing the same material and when extra pages helped.')
h('What we found')
para('Across six questions, the highest average score came from giving the five roles four pages. The final answers scored 70.8% on token F1, compared with 57.8% for the initial answers. Most of that difference came from one question about Henry I. On three of the six questions, the score stayed exactly the same.')
h('How to read the scores')
para('Token F1 measures how closely an answer matches the wording of the reference. We counted the words and numbers the two answers share, including repetitions, doubled that count and divided by the total number of tokens in both answers. A short, correct answer can score poorly if the reference includes extra details.')
end()
page('How we ran the experiment','The same questions, two amounts of evidence and two answers to compare')
para('We adapted the approach described by Han and colleagues [1]. Their system searches text and images separately using ColBERTv2 and ColPali. It uses Llama and Qwen for reasoning. To run our version on a laptop, we ranked pages locally and used Gemini 3.5 Flash-Lite through an API for all five roles.')
h('Choosing the pages')
para('We took the first ten questions in the FetaTab file [3]. They covered six PDFs with 122 pages. We used the authors’ extraction code [2] to save each page as text and as an image. For each question, BM25 ranked pages within the assigned PDF according to how often the search words appeared, how rare they were and the length of each page.')
para('We kept the first page as a simple baseline. We then checked how many distinct words and numbers from the reference answer appeared in each selection, leaving out common words. The reference answers played no part in choosing the pages.')
metrics=json.loads(Path('FetaTab/results.json').read_text(encoding='utf8'))['metrics']
table([['Pages selected','Mean word coverage']]+[[label,f'{metrics[k]:.1%}'] for k,label in [('first_page','First page of the document'),('top1','Highest-ranked page (Top 1)'),('top4','Four highest-ranked pages (Top 4)')]],[59,535])
para('Four pages gave the model more chances to find the right words. They also gave it more chances to find those words in unrelated rows. The 96.1% figure tells us how much vocabulary was present. It cannot tell us how many answers were correct.')
h('From a first draft to a final answer')
para('The General agent read the selected text and page images. We saved its draft as the single-response baseline. The Critical agent checked the draft for missing details. Its comments went to two specialists. One read the extracted text, while the other inspected the page images. The Summary agent combined their findings with the draft.')
para('We completed this process for six questions from two PDFs, one about Ben Platt and one listing French monarchs. Each question ran with one page and with four, giving us 12 comparisons. The remaining four questions contributed only to the retrieval results.')
end()
page('What changed after review?','Scores for the six questions with complete answers')
para('The scores below are token F1 percentages. Each question counts equally in the mean.')
table([['Question','Top 1 draft','Top 1 final','Top 4 draft','Top 4 final']]+[[s]+[f'{v:.1f}' for v in vals(i)] for i,s in enumerate(['Music Box Theatre','Platt’s role','Philip I','Henry I','Son of Louis X','Louis VI'])]+[['Mean']+[f'{v:.1f}' for v in m]],[59,275,359,449,535])
h('Why one question matters so much')
para('For Henry I, the first answer reported insufficient evidence even with four pages. The final answer supplied both the reign dates, 1031–1060, and his place as the third monarch of the House of Capet. That raised the score from 0 to 80. If we leave out this question, the average gain of 13.0 points becomes a loss of 0.4 points.')
para('Philip I shows how review can also lose useful information. The draft described him as fourth in the table. The final answer kept his reign dates but left out his position. The reference specifically calls him the fourth king from the House of Capet.')
h('What the scores miss')
para('“John I the Posthumous” answers the question about Louis X’s son. The reference also gives dates and titles, so the final response scored only 60.6%. No answer matched the reference word for word, even after we ignored case and punctuation.')
para('Our results give us a reason to test the review step on more documents. Six questions are too few to tell whether it usually helps. We would next grade the requested facts separately. The paper uses GPT-4o to judge answers, so its accuracy scores and our F1 scores measure different things.')
h('References')
for i,(t,u) in enumerate([('Han et al. (2025). MDocAgent: A Multi-Modal Multi-Agent Framework for Document Understanding.','https://arxiv.org/abs/2503.13964'),('AIMING Lab. MDocAgent source code. GitHub.','https://github.com/aiming-lab/MDocAgent'),('Lillianwei. Mdocagent-dataset, FetaTab questions and documents. Hugging Face.','https://huggingface.co/datasets/Lillianwei/Mdocagent-dataset/tree/main/FetaTab')],1):
 put(52,y,f'[{i}] {t}',10,2,gray);p.insert_link({'kind':f.LINK_URI,'from':f.Rect(52,y-10,543,y+2),'uri':u});y+=15
 web.append(f'<div><a href="{u}">[{i}] {t}</a></div>')
end()
doc.subset_fonts()
doc.save('MDocAgent-Report.pdf',garbage=4,deflate=True)
Path('MDocAgent-Report.html').write_text(''.join(web),encoding='utf8')
