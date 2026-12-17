from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement as X
from docx.oxml.ns import qn
D=Document();s=D.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(2.2);s.top_margin=s.bottom_margin=Cm(2.1)
def put(p,t,n=11,c='243747',b=False):
 r=p.add_run(t);r.font.name='Calibri';r._element.rPr.rFonts.set(qn('w:eastAsia'),'微软雅黑');r.font.size=Pt(n);r.font.bold=b;r.font.color.rgb=RGBColor.from_string(c);f=p.paragraph_format;f.line_spacing=Pt(n*1.65);f.space_before=Pt(6 if b else 0);f.space_after=Pt(6);return p
def p(t):put(D.add_paragraph(),t)
def h(t):put(D.add_paragraph(style='Heading 2'),t,14,'126C70',True)
def title(t):put(D.add_paragraph(style='Heading 1'),t,21,'153751',True)
def tab(rows,w):
 a=D.add_table(rows=0,cols=len(w));a.autofit=False
 for col,v in zip(a.columns,w):col.width=Cm(v)
 for i,row in enumerate(rows.split('\n')):
  for cell,t,v in zip(a.add_row().cells,row.split('|'),w):
   cell.width=Cm(v);x=X('w:shd');x.set(qn('w:fill'),'19465D' if not i else ('EAF3F4' if i%2 else 'F3F6F9'));cell._tc.get_or_add_tcPr().append(x);q=put(cell.paragraphs[0],t,10,'FFFFFF' if not i else '233E50',not i);q.paragraph_format.space_before=Pt(4);q.paragraph_format.space_after=Pt(4)
put(s.header.paragraphs[0],'数据科学导论     /     期末项目研究方案                                      上海市农产品价格监测',9,'126C70',True);q=put(s.footer.paragraphs[0],'小组讨论稿     •     2026.12                                      上海青菜与猪肉批零价格研究      /      ',9,'587183');x=X('w:fldSimple');x.set(qn('w:instr'),'PAGE');q._p.append(x)