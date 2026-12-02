(() => {
  const presets = [
    {name:'한 장면과 한마디', ids:['B03','B33'], flow:'장면 → 한마디', why:'사진 한 장과 짧은 말을 차례로 보여 줍니다.'},
    {name:'질문과 답', ids:['B06','B29'], flow:'질문 → 답', why:'한 가지 궁금증을 두 장으로 이어 줍니다.'},
    {name:'세 장의 시선', ids:['B08','B10','B37'], flow:'장면 → 디테일 → 마무리', why:'한 장면을 다른 거리에서 살펴봅니다.'},
    {name:'두 가지 비교', ids:['B06','B16','B33'], flow:'질문 → 비교 → 한마디', why:'두 선택지를 보여 주고 생각을 더합니다.'},
    {name:'장소를 살펴보는 순서', ids:['B03','B28','B48','B50'], flow:'첫 장면 → 장소 → 이동 경로 → 안내', why:'공간을 소개하고 방문할 때 필요한 정보를 붙입니다.'},
    {name:'사진 속 사람들', ids:['B32','B49','B09','B33'], flow:'한 사람 → 여러 사람 → 두 장면 → 한마디', why:'여러 얼굴과 장면을 차례로 보여 줍니다.'},
    {name:'하루를 따라가요', ids:['B01','B08','B14','B10','B37'], flow:'시작 → 장면 → 연속된 순간 → 디테일 → 마무리', why:'시간 순서에 맞춰 사진을 엮기 좋습니다.'},
    {name:'궁금증을 풀어봐요', ids:['B06','B29','B26','B27','B42'], flow:'질문 → 답 → 준비 → 방법 → 다시 묻기', why:'궁금한 점에서 시작해 실제로 할 수 있는 일을 전합니다.'},
    {name:'여섯 장의 기록', ids:['B02','B08','B19','B10','B33','B40'], flow:'제목 → 장면 → 모음 → 세부 → 말 → 기록', why:'사진의 넓은 모습과 작은 부분을 번갈아 보여 줍니다.'},
    {name:'처음부터 차근차근', ids:['B06','B28','B51','B27','B50','B39'], flow:'질문 → 장소 → 일정 → 방법 → 안내 → 다음 소식', why:'순서대로 읽어야 하는 정보를 여러 장에 나눕니다.'},
    {name:'한 주제 여러 관점', ids:['B01','B18','B31','B33','B47','B10','B37'], flow:'주제 → 전체 → 두 장면 → 한마디 → 항목 → 세부 → 마무리', why:'하나의 주제를 여러 거리와 관점에서 전합니다.'},
    {name:'사람과 순간', ids:['B32','B49','B09','B36','B14','B33','B37'], flow:'소개 → 여러 얼굴 → 대화 → 두 자리 → 연속 장면 → 말 → 마무리', why:'사람과 현장에서 포착한 순간을 중심으로 엮습니다.'},
    {name:'방문 전 한눈에', ids:['B04','B28','B48','B51','B26','B27','B50','B42'], flow:'날짜 → 장소 → 경로 → 일정 → 준비 → 방법 → 안내 → 질문', why:'방문하기 전에 필요한 내용을 나누어 읽을 수 있습니다.'},
    {name:'여덟 장의 앨범', ids:['B07','B23','B19','B08','B14','B10','B46','B37'], flow:'첫 장 → 앨범 → 모음 → 한 장면 → 연속 컷 → 세부 → 물건 → 마지막 사진', why:'사진이 다양한 날 앨범을 넘기듯 보여 줍니다.'},
    {name:'한눈에 보고 자세히', ids:['B01','B18','B08','B10','B21','B47','B33','B40','B37'], flow:'주제 → 전체 → 장면 → 세부 → 세 가지 → 항목 → 말 → 기록 → 마무리', why:'한 장에서 전체를 보여 준 뒤 여러 관점을 살펴봅니다.'},
    {name:'질문으로 이어가는 이야기', ids:['B06','B29','B31','B24','B27','B32','B33','B34','B42'], flow:'질문 → 답 → 비교 → 안내 → 방법 → 소개 → 말 → 장면 → 질문', why:'독자의 궁금증을 따라 차례로 내용을 소개합니다.'},
    {name:'열 장의 현장 기록', ids:['B01','B02','B08','B14','B19','B10','B36','B33','B40','B37'], flow:'시작 → 기록 제목 → 장면 → 연속 순간 → 모음 → 세부 → 두 시선 → 말 → 기록 → 마무리', why:'사진과 이야기가 충분할 때 장면의 리듬을 바꿔 가며 엮습니다.'},
    {name:'열 장의 정보 안내', ids:['B06','B29','B28','B48','B51','B26','B27','B50','B31','B42'], flow:'질문 → 답 → 장소 → 경로 → 일정 → 준비 → 방법 → 안내 → 선택지 → 질문', why:'필요한 정보를 한 장씩 나누어 안내합니다.'}
  ];
  const key = 'breeding.feed.sequences.v1';
  const get = id => document.getElementById(id);
  const announce = message => { get('seqStatus').textContent = message; };
  function valid(seq) {
    return seq && typeof seq.name === 'string' && Array.isArray(seq.ids)
      && seq.ids.every(id => typeof id === 'string' && window.feedCatalogById(id));
  }
  function copyContent(seq) {
    const notes = Array.isArray(seq?.notes) ? seq.notes : [];
    const photos = Array.isArray(seq?.photos) ? seq.photos : [];
    return {
      caption: typeof seq?.caption === 'string' ? seq.caption : '',
      message: typeof seq?.message === 'string' ? seq.message : '',
      cover: typeof seq?.cover === 'string' ? seq.cover : '',
      photos: (seq?.ids || []).map((_, i) => {
        const photo = photos[i];
        return typeof photo?.id === 'string' && typeof photo?.name === 'string' ? {id:photo.id,name:photo.name} : null;
      }),
      notes: (seq?.ids || []).map((_, i) => {
        const note = notes[i];
        return typeof note?.label === 'string' && typeof note?.value === 'string' ? {...note} : null;
      })
    };
  }
  function readStore() {
    try {
      const stored = JSON.parse(localStorage.getItem(key) || '{}');
      return {
        saved: Array.isArray(stored.saved) ? stored.saved.filter(s => valid(s) && typeof s.key === 'string') : [],
        draft: valid(stored.draft) ? {...stored.draft, ...copyContent(stored.draft)} : null
      };
    } catch { return {saved:[], draft:null}; }
  }
  const store = readStore();
  let draft = store.draft;
  let dragIndex = null;
  function persist(entry) {
    try {
      const saved=readStore().saved;
      if(entry){
        const index=saved.findIndex(s=>s.key===entry.key);
        if(index<0)saved.push(entry); else saved[index]=entry;
      }
      localStorage.setItem(key, JSON.stringify({saved,draft}));
      store.saved=saved;
      return true;
    }
    catch { announce('초안을 저장할 수 없어요. 이 창에서는 계속 편집할 수 있어요.'); return false; }
  }
  function button(label, className) {
    const el = document.createElement('button');
    el.type='button'; el.className=className; el.textContent=label;
    return el;
  }
  const cardOptions = document.createDocumentFragment();
  for (const c of cards) cardOptions.append(new Option(c.title,c.id));
  get('seqPicker').append(new Option('시안 선택',''),cardOptions.cloneNode(true));
  function shelfTile(parent, seq, onClick) {
    const tile=button('','seq-recipe'), strip=document.createElement('span');
    strip.className='seq-strip';
    for(const id of seq.ids) {
      const img=new Image(); img.alt=''; img.src=feedCatalogById(id).image; strip.append(img);
    }
    const title=document.createElement('strong'), count=document.createElement('span');
    count.className='seq-count'; count.textContent=' · '+seq.ids.length+'장';
    title.append(seq.name,count);
    const desc=document.createElement('small'); desc.textContent=seq.why || seq.ids.map(id => feedCatalogById(id).title).join(' → ');
    tile.append(strip,title,desc); tile.onclick=onClick; parent.append(tile);
  }
  function shelf() {
    get('seqShelf').hidden=false; get('seqWorkbench').hidden=true;
    const list=get('seqSaved'); list.replaceChildren();
    store.saved.forEach(s=>shelfTile(list,s,()=>start(s)));
    get('seqSavedSection').hidden=!store.saved.length;
    get('seqResume').hidden=!draft;
  }
  function start(seq) {
    if(draft?.dirty && !confirm('지금 작성 중인 초안 대신 이 구성을 열까요? 저장한 초안은 다시 열 수 있어요.')) return false;
    draft={name:seq?.name || '',ids:[...(seq?.ids || [])],source:seq?.key || null,dirty:false,...copyContent(seq)};
    announce(''); persist(); workbench();
    return true;
  }
  function workbench() {
    get('seqShelf').hidden=true; get('seqWorkbench').hidden=false;
    get('seqName').value=draft.name;
    get('seqMessage').hidden=!draft.message;
    get('seqMessage').open=false;
    get('seqMessageText').textContent=draft.message;
    get('seqCoverLabel').hidden=!draft.cover;
    get('seqCover').value=draft.cover;
    get('seqCaption').value=draft.caption;
    get('seqCopyCaption').hidden=!draft.caption.trim();
    get('seqPicker').value=''; get('seqAdd').disabled=true;
    drawRows();
  }
  function change() {
    draft.dirty=true; announce(''); persist(); drawRows();
  }
  function reorder(from,to) {
    if(from===to || from<0 || to<0 || from>=draft.ids.length || to>=draft.ids.length) return;
    const [id]=draft.ids.splice(from,1); draft.ids.splice(to,0,id);
    const [note]=draft.notes.splice(from,1); draft.notes.splice(to,0,note);
    const [photo]=draft.photos.splice(from,1); draft.photos.splice(to,0,photo);
    change();
    get('seqSlides').children[to]?.querySelector('select').focus({preventScroll:true});
  }
  function drawRows() {
    const list=get('seqSlides');list.replaceChildren();
    const example=presets.find(p=>p.ids.length===draft.ids.length && p.ids.every((id,i)=>id===draft.ids[i]));
    get('seqFlow').textContent=example?.flow || (draft.ids.length?'총 '+draft.ids.length+'장':'첫 장에 쓸 시안을 골라 주세요.');
    get('seqSave').disabled=!draft.ids.length;
    draft.ids.forEach((id,index)=>{
      const c=feedCatalogById(id), row=document.createElement('li'), note=draft.notes[index], photo=draft.photos[index];
      row.className='seq-row'; row.dataset.id=id;
      const pos=document.createElement('span');pos.className='seq-handle';pos.textContent=String(index+1).padStart(2,'0');
      pos.title='끌어서 순서 이동';pos.draggable=true;
      pos.addEventListener('dragstart',ev=>{dragIndex=index;ev.dataTransfer.effectAllowed='move';ev.dataTransfer.setData('text/plain',String(index));});
      pos.addEventListener('dragend',()=>{dragIndex=null;list.querySelectorAll('.drag-over').forEach(r=>r.classList.remove('drag-over'));});
      row.addEventListener('dragover',ev=>{if(dragIndex!==null){ev.preventDefault();row.classList.add('drag-over');}});
      row.addEventListener('dragleave',()=>row.classList.remove('drag-over'));
      row.addEventListener('drop',ev=>{if(dragIndex!==null){ev.preventDefault();const from=dragIndex;dragIndex=null;row.classList.remove('drag-over');reorder(from,index);}});
      const img=new Image(); img.alt=''; img.src=c.image;
      const select=document.createElement('select');select.setAttribute('aria-label',(index+1)+'번째 장 시안');
      select.append(cardOptions.cloneNode(true));select.value=id;
      select.onchange=()=>{draft.ids[index]=select.value;change();list.children[index].querySelector('select').focus();};
      const controls=document.createElement('div');controls.className='seq-actions';
      const actions=[
        ['앞으로',()=>reorder(index,index-1),index===0],
        ['뒤로',()=>reorder(index,index+1),index===draft.ids.length-1],
        ['편집',()=>window.openFeedEditor(c,{position:index+1,note,photo,cover:index===0 ? draft.cover : ''}),false],
        ['빼기',()=>{draft.ids.splice(index,1);draft.notes.splice(index,1);draft.photos.splice(index,1);change();(list.children[Math.min(index,list.children.length-1)]?.querySelector('select') || get('seqPicker')).focus();},false]
      ];
      actions.forEach(([label,act,disabled])=>{const b=button(label,'');b.setAttribute('aria-label',(index+1)+'번째 장 '+label);b.onclick=act;b.disabled=disabled;controls.append(b);});
      row.append(pos,img,select,controls);
      if (note || photo) {
        const text = document.createElement('p'); text.className = 'seq-slide-note';
        text.textContent = [photo?.name, note?.label, note?.value].filter(Boolean).join(' · '); row.append(text);
      }
      list.append(row);
    });
  }
  const resume=button('작성하던 초안 열기','plain');resume.id='seqResume';resume.onclick=workbench;
  get('seqBlank').before(resume);
  const lengthPicker=get('seqLength');
  [...new Set(presets.map(p=>p.ids.length))].sort((a,b)=>a-b)
    .forEach(n=>lengthPicker.append(new Option(n+'장',String(n))));
  function showPresets() {
    get('seqRecipes').replaceChildren();
    presets.filter(p=>!lengthPicker.value || p.ids.length===Number(lengthPicker.value))
      .forEach(p=>shelfTile(get('seqRecipes'),p,()=>start(p)));
  }
  lengthPicker.onchange=showPresets;
  showPresets();
  window.addEventListener('storage',e=>{
    if(e.key===key){ store.saved=readStore().saved; if(!get('seqShelf').hidden)shelf(); }
  });
  get('seqBlank').onclick=()=>start(null);
  get('seqBack').onclick=()=>{announce('');shelf();};
  get('seqName').oninput=()=>{draft.name=get('seqName').value;draft.dirty=true;announce('');persist();};
  get('seqCover').oninput=()=>{draft.cover=get('seqCover').value;draft.dirty=true;announce('');persist();};
  get('seqCaption').oninput=()=>{
    draft.caption=get('seqCaption').value;draft.dirty=true;
    get('seqCopyCaption').hidden=!draft.caption.trim();announce('');persist();
  };
  get('seqCopyCaption').onclick=async()=>{
    const field = get('seqCaption');
    try { await navigator.clipboard.writeText(field.value); announce('게시글 문구를 복사했어요.'); }
    catch { field.focus();field.select();announce('선택한 게시글 문구를 복사해 주세요.'); }
  };
  get('seqPicker').onchange=()=>{get('seqAdd').disabled=!get('seqPicker').value;};
  get('seqAdd').onclick=()=>{
    const id=get('seqPicker').value;if(!id)return;
    draft.ids.push(id);draft.notes.push(null);draft.photos.push(null);change();
  };
  get('seqSave').onclick=()=>{
    const name=draft.name.trim();
    if(!name){announce('저장할 피드 이름을 적어 주세요.');get('seqName').focus();return;}
    if(!draft.ids.length)return;
    const existing=store.saved.find(s=>s.key===draft.source);
    const entry={key:existing?.key || crypto.randomUUID(),name,ids:draft.ids.slice(),...copyContent(draft)};
    const oldSource=draft.source;
    draft.source=entry.key; draft.name=name; draft.dirty=false;
    if(persist(entry))announce('‘'+name+'’ 초안을 이 기기에 저장했어요.');
    else { draft.source=oldSource; draft.dirty=true; }
  };
  window.openFeedSequence = seq => {
    if (start(seq) && !get('sequences').open) {
      get('sequences').showModal();
      get('seqName').focus();
    }
  };
  get('sequenceMode').onclick=()=>{ if(!get('sequences').open) { shelf(); get('sequences').showModal(); } };
  get('seqClose').onclick=()=>get('sequences').close();
  shelf();
})();
