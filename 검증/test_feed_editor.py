"""오프라인 도감에서 실제 사진 교체·문구 이동·PNG 및 재편집을 왕복한다."""
import base64
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
catalog = root / 'build/피드-템플릿-도감.html'


def open_card(page, key):
    page.locator('#query').fill(key)
    page.locator('.thumb').click()
    page.locator('#openEditor').click()
    page.locator('.fe-stage canvas').wait_for()


def save_file(page, button, target):
    with page.expect_download() as event:
        page.locator(button).click()
    event.value.save_as(target)


with TemporaryDirectory() as temp, sync_playwright() as driver:
    tmp = Path(temp)
    photo = tmp/'photo.jpg'
    sample = Image.new('RGB', (320,240), '#476F61')
    sample.paste('#E6D5BA', (128,24,288,168))
    sample.save(photo)
    browser = driver.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width':1320, 'height':930})
    page.context.set_offline(True)
    page.on('dialog', lambda d: d.accept())
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(catalog.as_uri())
    failures = page.evaluate("""async () => {
      const errors=[];
      const logo = new Image();logo.src=feedScenes.logo;await logo.decode();
      const ref=document.createElement('canvas');ref.width=240;ref.height=52;
      const lc=ref.getContext('2d');lc.drawImage(logo,0,0,240,52);const mask=lc.getImageData(0,0,240,52).data;
      let solid=0,clear=0;
      for(let i=0;i<mask.length;i+=4){
        if(mask[i+3]===0)clear++;
        if(mask[i+3]===255){solid++;if(mask[i]!==0||mask[i+1]!==204||mask[i+2]!==85)throw Error('로고 색');}
      }
      if(!solid||!clear)throw Error('로고 투명도');
      for(const c of cards){
        const ops=feedScenes.cards[c.id],cv=document.createElement('canvas');
        const bounds=await paintFeed(cv,c,ops);
        const boxes=ops.map((op,i)=>op.type==='text'?bounds[i]:null).filter(Boolean);
        if(boxes.some(b=>b.y<0||b.x<0||b.x+b.w>1081||b.y+b.h>1260))errors.push(c.id+' 경계');
        boxes.forEach((a,i)=>boxes.slice(i+1).forEach(b=>{
          if(Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>1 && Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>1)errors.push(c.id+' 겹침');
        }));
        const result=cv.getContext('2d').getImageData(420,1260,240,52).data;
        for(let i=0;i<mask.length;i+=4)if(mask[i+3]===255 && (result[i]!==0||result[i+1]!==204||result[i+2]!==85)){errors.push(c.id+' 로고');break;}
      }
      return errors;
    }""")
    assert not failures, failures

    open_card(page, 'B50')
    ops = page.evaluate('feedScenes.cards.B50')
    index = next(i for i,o in enumerate(ops) if o.get('bubble'))
    page.locator(f'.fe-texts [data-index="{index}"]').click()
    marker = page.locator('.fe-select')
    marker.wait_for(state='visible')
    box = marker.bounding_box()
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    page.mouse.dblclick(x,y)
    page.locator('.fe-inline').fill('여기서 만나요')
    page.locator('.fe-inline').press('Tab')
    box = marker.bounding_box()
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    page.mouse.move(x,y); page.mouse.down(); page.mouse.move(x+33,y+25,steps=6); page.mouse.up()

    data = base64.b64encode(photo.read_bytes()).decode()
    page.locator('.fe-stage').evaluate("""(stage,encoded)=>{
      const transfer=new DataTransfer(),bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
      transfer.items.add(new File([bytes],'가평.jpg',{type:'image/jpeg'}));
      const r=stage.getBoundingClientRect();
      stage.dispatchEvent(new DragEvent('drop',{dataTransfer:transfer,clientX:r.x+r.width*.5,clientY:r.y+r.height*.5,bubbles:true,cancelable:true}));
    }""", data)
    project = tmp/'edit.json'
    save_file(page,'.fe-save',project)
    saved = json.loads(project.read_text())
    assert saved['template']=='B50'
    assert saved['ops'][index]['text']=='여기서 만나요' and saved['ops'][index]['bubble']
    assert saved['ops'][index]['x']>ops[index]['x']+20 and saved['ops'][index]['y']>ops[index]['y']+20
    assert any(o.get('asset','').endswith(data) for o in saved['ops'])
    page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{window.editedBrief=text}}})")
    page.locator('.fe-actions summary').click()
    page.locator('.fe-memo').click()
    memo=page.evaluate('window.editedBrief')
    assert '여기서 만나요' in memo and '말풍선' in memo and f"X {saved['ops'][index]['x']} " in memo
    save_file(page,'.fe-export',tmp/'first.png')
    with Image.open(tmp/'first.png') as img:
        assert img.size==(1080,1350)
        expected=hashlib.sha256(img.convert('RGB').tobytes()).digest()
    page.locator('.fe-close').click()
    page.reload(); open_card(page,'B51')
    page.locator('.fe-project-file').set_input_files(project)
    page.wait_for_function("document.querySelector('.fe-status').textContent.includes('불러왔')")
    assert page.locator('.fe-title').get_attribute('data-card') == 'B50'
    save_file(page,'.fe-export',tmp/'again.png')
    with Image.open(tmp/'again.png') as img:
        assert hashlib.sha256(img.convert('RGB').tobytes()).digest()==expected

    page.locator('.fe-close').click()
    page.set_viewport_size({'width':390,'height':844})
    open_card(page,'B49')
    assert page.locator('.fe-photos button').count()==4
    assert page.locator('.feed-editor').evaluate('d=>d.scrollWidth<=d.clientWidth+1')
    with page.expect_file_chooser() as choose:
        page.locator('.fe-photos button').nth(2).click()
    choose.value.set_files(str(photo))
    save_file(page,'.fe-save',tmp/'four.json')
    slots=[o['asset'] for o in json.loads((tmp/'four.json').read_text())['ops'] if o['type']=='photo']
    assert len(slots)==4 and [s.startswith('data:') for s in slots]==[False,False,True,False]
    page.goto(catalog.as_uri()+'?template=B58')
    assert page.locator('.fe-title').get_attribute('data-card') == 'B58'
    assert page.locator('.fe-photos button').count()==9
    with page.expect_file_chooser() as choose:
        page.locator('.fe-photos button').last.click()
    choose.value.set_files(str(photo))
    nine=tmp/'nine.json'
    save_file(page,'.fe-save',nine)
    nine_slots=[op['asset'] for op in json.loads(nine.read_text())['ops'] if op['type']=='photo']
    assert nine_slots[:8]==[f'slot{i}' for i in range(1,9)] and nine_slots[8].startswith('data:')
    page.locator('.fe-project-file').set_input_files(nine)
    page.wait_for_function("document.querySelector('.fe-status').textContent.includes('불러왔')")
    page.goto(catalog.as_uri()+'?template=B77')
    page.locator('.fe-texts button').first.click()
    assert page.locator('.fe-text-value').input_value()==''
    page.locator('.fe-text-value').fill('산책길에서')
    save_file(page,'.fe-save',tmp/'optional.json')
    assert '산책길에서' in (tmp/'optional.json').read_text()

    for template,points in [('B78',[(.05,.25),(.5,.4)]),('B86',[(.18,.4),(.85,.4)])]:
        page.goto(catalog.as_uri()+'?template='+template)
        for slot,(x,y) in enumerate(points,1):
            page.wait_for_function("document.querySelector('.fe-stage canvas').getContext('2d').getImageData(540,500,1,1).data[3]===255")
            page.locator('.fe-stage').evaluate("""(stage,[photo,x,y])=>{
              const dt=new DataTransfer(),bytes=Uint8Array.from(atob(photo),s=>s.charCodeAt(0));
              dt.items.add(new File([bytes],'picture.jpg',{type:'image/jpeg'}));
              const r=stage.getBoundingClientRect();
              stage.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,clientX:r.x+r.width*x,clientY:r.y+r.height*y,bubbles:true,cancelable:true}));
            }""",[data,x,y])
            project=tmp/f'{template}-{slot}.json'
            save_file(page,'.fe-save',project)
            slots=[op['asset'] for op in json.loads(project.read_text())['ops'] if op['type']=='photo']
            assert [s.startswith('data:') for s in slots]==[i<slot for i in range(2)], (template,slot)
        page.locator('.fe-project-file').set_input_files(project)
        page.wait_for_function("document.querySelector('.fe-status').textContent.includes('불러왔')")
    assert not errors, errors
    browser.close()
    print('rendered layouts / green transparent brand / text + bubble drag / drop + file picker / PNG 1080×1350 / pixel-identical project round trip / mobile PASS')
