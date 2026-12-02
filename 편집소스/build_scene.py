"""도감 시안 등록, 좌표 변환, 편집 데이터 생성."""
from pathlib import Path
from PIL import ImageFont
import base64
import copy
import json
from functools import partial
import scene_drawing as drawing
from scene_drawing import (A, D, S, R, catalog, scenes, fonts, c, txt, pic, rect, line, tag,
                           deco, head, photo_head, wide_head, rows, bubbles,
                           cream, ink, lime, pink, gold, blue, red, white, black, sage)
from legacy_layouts import register as register_legacy
from legacy_copy import sample, directions

register_legacy(c, txt, pic, rect, line, tag, deco, head, photo_head, wide_head, rows, bubbles,
                cream, ink, lime, pink, gold, blue, red, white, black, sage)

from cltoo_covers import register as register_covers
from cltoo_inners import register as register_inners
from cltoo_more import register as register_more

def photo_shade(y, height, top=False):
 drawing.ops.append(dict(type='fade', x=0, y=3*y, w=1080, h=3*height, top=top))

column_text = partial(txt, column=True)
cltoo_refs, cltoo_recipes = register_covers(c, column_text, pic, rect, line, tag, photo_shade)
inner_refs, inner_recipes = register_inners(c, column_text, pic, rect, line, tag)
cltoo_refs.update(inner_refs)
cltoo_recipes.update(inner_recipes)
more_refs, more_recipes = register_more(c, column_text, pic, rect, line, tag, photo_shade)
cltoo_refs.update(more_refs)
cltoo_recipes.update(more_recipes)

from cltoo_exp_early import register as early_layouts
from cltoo_exp_middle import register as middle_layouts
from cltoo_exp_recent import register as recent_layouts
from cltoo_exp_pages import register as page_layouts

def add_layout(card_id, title, use, fields, count, source, draw, bg, recipe, observation):
 post, _, slide = source.partition('#')
 key = 'cltoo-' + post + ('-' + slide if slide else '')
 url = f'https://www.instagram.com/p/{post}/' + ('?img_index=' + slide if slide else '')
 # Preserve each card's own source description if the same post is reused.
 if key in cltoo_refs:
  key += '-' + card_id
 c(card_id, '', title, use, fields, count, key, draw, bg)
 cltoo_refs[key] = dict(title=title+' 배치 참고', url=url, note=observation)
 catalog[-1]['edition'] = 'expanded'
 cltoo_recipes[card_id] = recipe

for register_layouts in (early_layouts, middle_layouts, recent_layouts, page_layouts):
 register_layouts(add_layout, column_text, pic, rect, line, tag, photo_shade)


def replace_copy(op, text):
 # Use the same Pillow glyph bounds as the original layout. Shorten the font only
 # when a replacement would extend beyond the existing column.
 op['text']=text
 key = 'i' if op['weight']=='Italic' else ('s' if op['font']=='AppleMyungjo' else ('b' if op['weight']=='Bold' else 'm'))
 size=op['size']/3
 max_width=op['w']
 while True:
  font=ImageFont.truetype(fonts[key],R(size))
  bbox=font.getmask(text,mode='L').getbbox()
  if bbox is None:raise ValueError('empty label')
  width=(bbox[2]-bbox[0])*3/S
  if width<=max_width+1 or size<=6:break
  size-=.5
 op['size']=round(size*3,1)
 if op['align']=='가운데':
  left=op['x']+(op['w']-width)/2
 elif op['align']=='오른쪽':
  left=op['x']+op['w']-width
 else:
  left=op['x']
  op['w']=round(width+0.01,2)
 height=(bbox[3]-bbox[1])*3/S
 op['ink']=[round(left,2),op['y'],round(left+width,2),round(op['y']+height,2)]


catalog.sort(key=lambda card: int(card['id'][1:]))

for card in catalog:
 ops_for_card=scenes[card['id']]
 texts=[op for op in ops_for_card if op['type']=='text']
 if card['id'] in sample:
  labels=sample[card['id']]
  if len(texts)!=len(labels):
   raise ValueError(f"{card['id']}: {len(texts)} text layers, {len(labels)} labels")
  for op,text in zip(texts,labels):
   replace_copy(op,text)
 photo_index=0
 for op in ops_for_card:
  if op['type']=='photo':
   photo_index+=1
   op['asset']=f"slot{1 if card['id']=='B10' else photo_index}"
 card['title']={'B01':'두 줄 헤드라인','B11':'순간 중계 자막','B49':'소개하는 네 컷'}.get(card['id'],card['title'])
 if card['id'] in directions:
  card['use']=directions[card['id']][0]
  card['fields']=f"사진 {card['count']}장 · 제목과 설명"
 card['copyLines']=[op['text'] for op in texts[:2]]
 card['emphasis']=texts[{'B01':1,'B05':2,'B06':1,'B07':1,'B08':2,'B11':1,'B13':2,'B24':1,'B28':1,'B30':2,'B37':1,'B38':1,'B42':1,'B44':1,'B46':1,'B50':3}.get(card['id'],0)]['text'] if card['id'] in sample else max(texts,key=lambda op: op['size'])['text']
 if card['emphasis'] not in card['copyLines']:
  card['copyLines'].append(card['emphasis'])
 card['recipe']=cltoo_recipes[card['id']] if card['id'] in cltoo_recipes else directions[card['id']][1]
 card['fade']=any(op['type']=='fade' for op in ops_for_card)
 card.pop('image',None)

# Scale the entire design uniformly to make a clear footer for one green wordmark.
scale=.91
def transform(op):
 op=copy.deepcopy(op)
 for key in ('x','x2'):
  if key in op:op[key]=round(48.6+op[key]*scale,2)
 for key in ('y','y2','w','h','size','leading','r','width'):
  if key in op:op[key]=round(op[key]*scale,2)
 if 'ink' in op:
  a,b,c,d=op['ink'];op['ink']=[round(48.6+a*scale,2),round(b*scale,2),round(48.6+c*scale,2),round(d*scale,2)]
 if 'points' in op:op['points']=[[round(48.6+x*scale,2),round(y*scale,2)] for x,y in op['points']]
 if 'bubble' in op:
  for key in ('padX','padY','r'):op['bubble'][key]=round(op['bubble'][key]*scale,2)
 return op

for card in catalog:
 card['layers']=[{k:v for k,v in op.items() if k not in ('type','bubble')} for op in map(transform,scenes[card['id']]) if op['type']=='text']
 card['photos']=[{k:op[k] for k in ('x','y','w','h','shape') if k in op} for op in map(transform,scenes[card['id']]) if op['type']=='photo']
 if not card['layers']:raise ValueError(card['id'])
scenes={k:list(map(transform,v)) for k,v in scenes.items()}
assets={}
for index in range(1, max(card['count'] for card in catalog)+1):
 svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">
 <rect width="900" height="900" fill="#E8EEE9"/>
 <rect x="310" y="300" width="280" height="220" rx="18" fill="none" stroke="#96B09D" stroke-width="12"/>
 <circle cx="392" cy="369" r="23" fill="#96B09D"/>
 <path d="M335 487l86-87 52 48 45-43 48 82" fill="none" stroke="#96B09D" stroke-width="12" stroke-linejoin="round"/>
 <text x="450" y="610" fill="#607A67" text-anchor="middle" font-size="54" font-family="sans-serif">사진 {index}</text>
 </svg>'''
 assets[f'slot{index}']='data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()
brand='data:image/svg+xml;base64,'+base64.b64encode((A/'brand.svg').read_bytes()).decode()
payload={'cltooRefs':cltoo_refs,'cards':scenes,'assets':assets,'logo':brand,'meta':{card['id']:{key:card[key] for key in ('title','use','fields','recipe','copyLines','emphasis','layers','photos','fade')} for card in catalog},'newCards':catalog[48:]}
(D/'base-cards.json').write_text(json.dumps(catalog[:48],ensure_ascii=False))
(D/'scenes.js').write_text('window.feedScenes='+json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';')
print('scenes',len(scenes),'assets',len(assets),'bytes',(D/'scenes.js').stat().st_size)
