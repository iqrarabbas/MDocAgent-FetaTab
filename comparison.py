from pathlib import Path
import json,statistics as st,re,zipfile,html
from collections import Counter
import pymupdf as f
r=json.loads(Path('FetaTab/Original-six.json').read_text(encoding='utf8'))['results']
data=json.loads(Path('FetaTab/results.json').read_text(encoding='utf8'))
assert len(r)==12
for i,x in enumerate(r):
 assert x['question']==data['results'][i//2]['question'] and x['k']==[1,4][i%2]
 for role in ('General','Summary'):
  a,b=[re.findall(r'[^\W_]+',s.casefold()) for s in (x['trace'][role],x['answer'])]
  assert x['scores'][role]==[0,2*sum((Counter(a)&Counter(b)).values())/(len(a)+len(b))]
scores=[[100*x['scores'][role][1] for x in r[i:i+2] for role in ('General','Summary')] for i in range(0,12,2)]
m=[st.mean(c) for c in zip(*scores)]
print(m)
doc=f.open()
fonts=[f.Font(fontfile='C:/Windows/Fonts/'+n+'.ttf') for n in ['georgia','georgiab','calibri','calibrib']]
ink=(.09,.16,.22); teal=(.015,.41,.38); blue=(.28,.39,.61); gray=(.30,.35,.41); red=(.72,.25,.12); pale=(.93,.95,.96)
blocks=[];images=[]
def put(x,y,s,size=11,font=2,c=ink,right=False):
 w=fonts[font].text_length(s,fontsize=size)
 if right:x-=w
 assert 38<x and x+w<557,(s,x,w)
 p.insert_text((x,y),s,fontname='F'+str(font),fontsize=size,color=c)
def rect(x,y,w,h,c):p.draw_rect((x,y,x+w,y+h),color=None,fill=c)
def start(title,tag):
 global p,y
 p=doc.new_page(width=595,height=842)
 for i,font in enumerate(fonts):p.insert_font(fontname='F'+str(i),fontbuffer=font.buffer)
 put(49,43,'PAI    /    MDocAgent                                            FetaTab results',11,3,teal)
 put(546,43,'21 December 2026',10,2,gray,True)
 rect(49,53,497,1,teal)
 put(49,98,title,24,1)
 put(49,124,tag,12,2,gray)
 rect(49,786,497,.7,gray);put(49,805,'Document question answering    /    Gemini 3.5 Flash-Lite',10,2,gray);put(546,805,str(len(doc))+'    /    3',10,3,teal,True)
 blocks.extend([('new','PAI    /    MDocAgent     •     FetaTab results     /     21 December 2026'),('title',title),('tag',tag)])
 y=157
def para(s):
 global y
 blocks.append(('body',s));line=''
 for word in s.split()+[None]:
  if word is None or fonts[0].text_length(line+' '+word,fontsize=11.2)>495:
   put(49,y,line,11.2,0);y+=16.3;line=''
  if word:line=(line+' '+word).strip()
 y+=10
def head(s):
 global y
 blocks.append(('head',s));y+=7;put(49,y,s,14,1,teal);y+=24
def chart(a,b):
 global y
 images.append((p.number,a,b));blocks.append(('img',len(images)));y=b+25
def finish():
 print(len(doc),y);assert y<805
start('Did the agents improve the answer?','Six questions   /   Two PDF documents   /   One page versus four')
para('We asked Gemini to answer each question twice using the same evidence. First we saved its initial answer. Then we let it check the draft, read the text and inspect the page images before writing a final answer. The biggest change came when the first answer was “Insufficient evidence.”')
a=222
put(49,a+14,'Mean token F1 across six questions',13,3)
for x,c,t in [(49,blue,'Initial answer'),(188,teal,'After five roles')]:
 rect(x,a+29,10,10,c);put(x+16,a+38,t,11,2)
for j in range(2):
 yy=a+61+j*78
 put(49,yy+17,['Top 1','Top 4'][j],13,3);put(49,yy+34,['One page','Four pages'][j],10,2,gray)
 for k,c in enumerate([blue,teal]):
  v=m[j*2+k];z=yy+24*k
  rect(120,z,300,17,pale);rect(120,z,v*3,17,c);put(126+v*3,z+12,f'{v:.1f}%',11,3,c)
 put(546,yy+16,f'+{m[2*j+1]-m[2*j]:.1f}',15,3,teal,True);put(546,yy+33,'percentage points',10,2,gray,True)
put(49,a+215,'Each bar runs from 0 to 100%. Higher F1 means more word overlap with the reference.',10,2,gray)
chart(a,a+224)
head('The highest score came from four pages')
para('With four pages, the first answer averaged 57.8% F1. The final answer averaged 70.8%. The 13.0-point gain looks encouraging, but one question about Henry I accounts for more than the entire increase. We looked at all six answers to understand why.')
head('What we compared')
para('We used Gemini 3.5 Flash-Lite for all five roles. The General agent wrote the draft. The Critical agent checked it and sent the same feedback to the Text and Image agents. The Summary agent combined their findings with the draft. The comparison therefore includes the cost of four extra model calls per question and page setting.')
para('We completed both settings for six of the ten selected questions. Only those six enter the F1 averages. The other four appear in the retrieval analysis on page 3.')
finish()
start('One answer changed the average','How the final answer compared with the first draft on each question')
para('With four pages, two scores went up, three stayed the same and one fell. The chart shows the change for each question. The two numbers on the right are the original scores, so a tie at zero can be distinguished from a tie at a higher score.')
a=215
put(49,a+14,'Question topic',11,3);put(181,a+14,'Change in F1 (percentage points)',11,3);put(486,a+14,'Draft',11,3,ink,True);put(542,a+14,'Final',11,3,ink,True)
for i,title in enumerate(['Music Box Theatre','Platt’s role','Philip I','Henry I','Son of Louis X','Louis VI']):
 z=a+39+31*i;v,w=scores[i][2:];d=w-v
 rect(49,z-16,497,.6,pale);put(49,z,title,11.5,2)
 if d:
  c=teal if d>0 else red
  rect(229+min(0,d*2),z-10,abs(d*2),11,c)
  put(234+d*2 if d>0 else 224+d*2,z,f'{d:+.1f}',11,3,c,d<0)
 else:put(235,z,'0',11,2,gray)
 put(486,z,f'{v:.1f}%',11,2,ink,True);put(542,z,f'{w:.1f}%',11,3,ink,True)
rect(228.5,a+21,1,182,gray)
chart(a,a+210)
head('Henry I  /  A missing answer recovered')
para('The question asked for Henry’s reign and his place in the House of Capet. The draft said there was insufficient evidence. The final answer gave both details, 1031–1060 and third in the line. If we set that one question aside, the average change on the other five is a decline of 0.4 points.')
head('Philip I  /  A detail lost in review')
para('The draft placed Philip fourth in the table. The final response kept the dates but said it could not establish his overall rank. The reference asked for a narrower fact, fourth in the House of Capet. Checking each part of the question before summarising might have helped here.')
head('Why a correct answer can score 60.6%')
para('“The son of Louis X was John I the Posthumous.” That answers the question. The reference also gives his titles and the dates of his reign. Those extra words explain why the F1 score is well below 100%. None of the 24 answers matched the full reference word for word.')
finish()
start('What did four pages add?','Retrieval coverage   /   Ten questions across six PDFs and 122 pages')
para('Before asking Gemini to write anything, we checked whether the retrieved pages contained the words needed for an answer. BM25 ranked each PDF’s pages using only the question. We then compared the selected text with the reference answer.')
a=220
put(49,a+12,'Mean coverage of reference words and numbers',13,3)
for i,(key,label) in enumerate([('first_page','First page only'),('top1','Best-ranked page'),('top4','Four best pages')]):
 z=a+32+33*i;v=st.mean(x[key] for x in data['results'])
 put(49,z+12,label,11.5,2);rect(161,z,324,16,pale);rect(161,z,324*v,16,[gray,blue,teal][i]);put(542,z+12,f'{v:.1%}',12,3,ink,True)
put(49,a+143,'Each question has equal weight. Common words and repeated terms are excluded.',10.5,2,gray)
chart(a,a+151)
head('A useful word can still be in the wrong row')
para('For Henry I, the first page BM25 selected contained 44.4% of the reference terms. Four pages contained all of them. Even then, the General agent could not answer. Finding a name and two dates is easier than establishing that they belong to the same king.')
para('Across the ten questions, adding three pages raised coverage by 16.9 percentage points. Longer passages also collect more unrelated words. The 96.1% result measures how much reference vocabulary appeared in the text. It tells us nothing by itself about answer accuracy.')
head('How far can we take this result?')
para('The six completed questions came from just two documents about Ben Platt and French monarchs. We would repeat the comparison on more tables and grade each requested fact separately. That would help us tell whether a higher score reflects a better answer or simply wording closer to the reference.')
para('Our version ranks text and uses the corresponding images. Han et al. ranked text and images independently and used GPT-4o to judge correctness. Their published accuracy and our token F1 answer different questions.')
for i,(t,u) in enumerate([('Han et al. (2025)  /  MDocAgent, arXiv 2503.13964','https://arxiv.org/abs/2503.13964'),('FetaTab dataset  /  Lillianwei, Hugging Face','https://huggingface.co/datasets/Lillianwei/Mdocagent-dataset/tree/main/FetaTab')]):
 put(49,y,t,10,3,teal);p.insert_link({'kind':f.LINK_URI,'from':f.Rect(49,y-10,490,y+2),'uri':u});blocks.append(('ref',t+'  '+u));y+=15
finish()
doc.save('Results-Comparison.pdf',deflate=True,garbage=4)
doc=f.open('Results-Comparison.pdf');o=f.open();q=o.new_page(width=1050,height=496)
for i in range(3):q.show_pdf_page(f.Rect(350*i,0,350*(i+1),496),doc,i)
q.get_pixmap().save('comparison-preview.png')
ns='http://schemas.openxmlformats.org/'
rel=ns+'officeDocument/2006/relationships'
w=ns+'wordprocessingml/2006/main'
draw=ns+'drawingml/2006/'
with zipfile.ZipFile('Results-Comparison.docx','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml',f'<Types xmlns="{ns}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
 root=f'<Relationships xmlns="{ns}package/2006/relationships">'
 z.writestr('_rels/.rels',root+f'<Relationship Id="main" Type="{rel}/officeDocument" Target="word/document.xml"/></Relationships>')
 links=root
 out=f'<w:document xmlns:w="{w}" xmlns:r="{rel}" xmlns:a="{draw}main" xmlns:pic="{draw}picture" xmlns:wp="{draw}wordprocessingDrawing"><w:body>'
 for j,(kind,t) in enumerate(blocks):
  if kind=='img':
   n,a,b=images[t-1];z.writestr(f'word/media/chart{t}.png',doc[n].get_pixmap(clip=f.Rect(48,a,547,b),dpi=216).tobytes())
   links+=f'<Relationship Id="chart{t}" Type="{rel}/image" Target="media/chart{t}.png"/>'
   xy=f'cx="6200000" cy="{int(6200000*(b-a)/499)}"'
   out+=f'<w:p><w:pPr><w:spacing w:after="120"/></w:pPr><w:r><w:drawing><wp:inline><wp:extent {xy}/><wp:docPr id="{t}" name="Comparison {t}"/><a:graphic><a:graphicData uri="{draw}picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{t}" name="Chart {t}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="chart{t}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext {xy}/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
   continue
  size={'new':20,'title':43,'tag':22,'head':27,'body':22,'ref':17}[kind]
  color='03685F' if kind in ('new','head','ref') else '182B37'
  font='Georgia' if kind in ('title','head','body') else 'Calibri'
  br='<w:pageBreakBefore/>' if j and kind=='new' else ''
  bold='<w:b/>' if kind in ('title','head','new') else ''
  out+=f'<w:p><w:pPr>{br}<w:spacing w:after="150" w:line="268" w:lineRule="auto"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/>{bold}<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr><w:t>{html.escape(t)}</w:t></w:r></w:p>'
 z.writestr('word/document.xml',out+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="950" w:bottom="950" w:left="1000" w:right="1000" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr></w:body></w:document>')
 z.writestr('word/_rels/document.xml.rels',links+'</Relationships>')
import xml.etree.ElementTree as et
with zipfile.ZipFile('Results-Comparison.docx') as z:
 assert z.testzip() is None
 for name in z.namelist():
  if not name.endswith('png'):et.fromstring(z.read(name))

