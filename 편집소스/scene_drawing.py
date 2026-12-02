from pathlib import Path
from PIL import ImageFont
import math,re
D=Path(__file__).resolve().parent
A=D/'assets'
import copy
S=1.6
cream='#FBF6E8';ink='#163D33';lime='#D5F09B';pink='#F4BDCA';gold='#FFD370';blue='#B5D6EC';red='#AC3F35';white='#FFFFFF';black='#161B19';sage='#C1D9C2'
fonts={'b':str(Path.home()/'Library/Fonts/GmarketSansTTFBold.ttf'),'m':str(Path.home()/'Library/Fonts/GmarketSansTTFMedium.ttf'),'s':'/System/Library/Fonts/Supplemental/AppleMyungjo.ttf','i':'/System/Library/Fonts/Supplemental/Georgia Italic.ttf'}

catalog=[]
ops=[]
scenes={}
def R(v):return round(v*S)
def rect(x,y,w,h,c,r=0):
 ops.append(dict(type='rect',x=x*3,y=y*3,w=w*3,h=h*3,color=c,r=r*3))
def line(x,y,x2,y2,c=ink,w=1):
 ops.append(dict(type='line',x=x*3,y=y*3,x2=x2*3,y2=y2*3,color=c,width=w*3))
def txt(x,y,t,size=25,c=ink,face='b',width=None,align='왼쪽',*,column=False):
 width=width if width is not None else 353-x
 for j,tline in enumerate(t.split('\n')):
  if not tline:
   if t == '' and column:
    layer=dict(text='', x=x*3, y=y*3, w=width*3, font='Gmarket Sans TTF',
               weight='Medium', size=size*3, leading=round(size*3*1.21), color=c, align=align,
               ink=[x*3, y*3, x*3, y*3])
    layers.append(layer)
    ops.append(dict(type='text', **layer))
   continue
  fs=size; f=ImageFont.truetype(fonts[face],R(fs))
  while f.getlength(tline)>R(width) and fs>8:
   fs-=.5; f=ImageFont.truetype(fonts[face],R(fs))
  yy=y+j*size*1.21
  mask=f.getmask(tline,mode='L');visible=mask.getbbox()
  if visible is None:continue
  left,top,right,bottom=visible
  inkWidth=right-left
  if align=='가운데': px=R(x)+(R(width)-inkWidth)//2
  elif align=='오른쪽': px=R(x+width)-inkWidth
  else: px=R(x)
  py=R(yy)
  family,weight={'b':('Gmarket Sans TTF','Bold'),'m':('Gmarket Sans TTF','Medium'),'s':('AppleMyungjo','Regular'),'i':('Georgia','Italic')}[face]
  layer=dict(text=tline,x=round(x*3),y=round(yy*3),w=round(width*3) if column or align!='왼쪽' else math.ceil(inkWidth*3/S),font=family,weight=weight,size=round(fs*3,1),leading=round(size*3*1.21),color=c,align=align,ink=[round(v*3/S,2) for v in (px,py,px+inkWidth,py+bottom-top)])
  layers.append(layer)
  ops.append(dict(type='text',**layer))
def photo_head(k,top,bottom,center=False,accent=False,drop=0):
 pic(k)
 ops.append(dict(type='fade',x=0,y=705,w=1080,h=645))
 al='가운데' if center else '왼쪽'
 txt(18,315+drop,top,22,white,'m',324,al)
 txt(18,352+drop,bottom,32,lime if accent else white,'b',324,al)
def wide_head(k,top,bottom,center=False,accent=False):
 rect(0,0,360,450,ink)
 pic(k,0,0,360,274)
 al='가운데' if center else '왼쪽'
 txt(18,306,top,21,cream,'m',324,al)
 txt(18,346,bottom,31,lime if accent else cream,'b',324,al)
def pic(k,x=0,y=0,w=360,h=450,cx=.5,cy=.5,*,shape=None):
 ops.append(dict(type='photo',x=x*3,y=y*3,w=w*3,h=h*3,asset=str(k),cx=cx,cy=cy))
 if shape:
  ops[-1]['shape']=shape
def tag(x,y,t,bg=lime,fg=ink,size=11):
 f=ImageFont.truetype(fonts['b'],R(size));w=f.getlength(t)/S+19;rect(x,y,w,size+14,bg,9);ops.pop();txt(x+9,y+6,t,size,fg)
 ops[-1]['bubble']=dict(bg=bg,padX=27,padY=18,r=27)
def deco(x,y,c=gold,size=14):
 pts=[(x,y-size),(x+.30*size,y-.26*size),(x+size,y),(x+.27*size,y+.30*size),(x,y+size),(x-.28*size,y+.29*size),(x-size,y),(x-.27*size,y-.27*size)]
 ops.append(dict(type='poly',points=[[a*3,b*3] for a,b in pts],color=c))
def head(s,side=''):txt(18,17,s,11);txt(226,17,side,10,width=116,align='오른쪽');line(18,38,342,38)
def setcard(card_id,group,title,use,fields,count,ref,draw,bg=cream):
 if not re.fullmatch(r'B(?:0[1-9]|[1-9][0-9]+)', card_id):
  raise ValueError(f'잘못된 시안 번호: {card_id}')
 if card_id in scenes:
  raise ValueError(f'중복 시안 번호: {card_id}')
 global layers,ops
 layers=[];ops=[];draw()
 scenes[card_id]=copy.deepcopy(ops)
 catalog.append(dict(id=card_id,group=group,title=title,use=use,fields=fields,count=count,
                     ref=ref,layers=layers,bg=bg,photos=[],image=''))

def rows(entries,start,step,x=22):
 for j,(left,right) in enumerate(entries):
  y=start+j*step;line(x,y,360-x,y);txt(x,y+11,left,13);txt(111,y+9,right,17,width=220)
def bubbles():pic(2);tag(18,89,'나는 누워서.',cream,size=17);tag(173,60,'나는 앉아서.',lime,size=18)
def c(card_id,g,n,u,f,num,ref,fn,bg=cream):setcard(card_id,g,n,u,f,num,ref,fn,bg)
