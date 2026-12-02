(() => {
  const ideas = {
    moment: {label:'기억할 장면', example:'예: 문이 열리자 가장 먼저 고개를 내밀었어요.', cards:['B03','B08','B77'], terms:['장면','동작','순간','현장']},
    date: {label:'날짜·시간', example:'예: 토요일 오후 2시부터', cards:['B25','B04','B13'], terms:['날짜','일시','일정','시각','시간표','요일','오전','오후']},
    place: {label:'장소·가는 길', example:'예: 시립문화회관 앞 잔디광장', cards:['B48','B28','B07'], terms:['장소','주소','가는 길','경로','동선','광장'], cues:['장소','주소','가는 길','오시는 길','광장']},
    join: {label:'신청·참여 방법', example:'예: 금요일까지 공식 링크에서 신청', cards:['B27','B43','B50'], terms:['신청','참여','모집','방법']},
    tip: {label:'팁·준비물', example:'예: 현장에서 작성할 신청서를 미리 준비해요.', cards:['B26','B29','B10'], terms:['준비물','사용법','쓰는 법','질문','요령','팁']},
    record: {label:'기록·결과', example:'예: 세 팀이 새 프로그램을 먼저 써봤어요.', cards:['B38','B85','B12'], terms:['기록','결과','수치','순위']},
    quote: {label:'누군가의 한마디', example:'예: “다음에도 같이 와요.” — 참가자', cards:['B33','B32','B34'], terms:['인용','한마디','발언','인터뷰']},
    notice: {label:'알리고 싶은 소식', example:'예: 이번 주부터 체험 신청을 받아요.', cards:['B24','B50','B37'], terms:['공지','안내','소식','예고']},
    update: {label:'새로 달라진 점', example:'예: 이제 산책 기록을 한 화면에서 볼 수 있어요.', cards:['B93','B35','B39'], terms:['기능','변경','소식','화면'], cues:['새 기능','신기능','업데이트','달라진','바뀐','변경 사항']},
    audience: {label:'누가 이용하나요', example:'예: 처음 참여하는 가족도 신청할 수 있어요.', cards:['B30','B97','B47'], terms:['대상','조건','특징','소개']},
    compare: {label:'비교·고르는 기준', example:'예: 크기, 무게, 세척 방법을 비교했어요.', cards:['B92','B16','B89'], terms:['비교','기준','특징','항목']},
    buy: {label:'가격·구매처', example:'예: 19,000원, 공식 온라인몰에서 판매해요.', cards:['B95','B40','B90'], terms:['가격','구매','판매','살 수 있는 곳','정가']},
    help: {label:'입양·도움 방법', example:'예: 보호소 공식 안내에서 문의할 수 있어요.', cards:['B27','B43','B50'], terms:['입양','신청','방법','참여'], cues:['입양','보호소','임시보호','후원','봉사']}
  };
  const topics = {
    free: {label:'자유 주제', defaults:[]},
    care: {label:'강아지 육아 정보', defaults:['tip','audience','moment'], plans:[
      ['궁금한 점에 답하기', ['tip','audience'], 1],
      ['실제 상황부터', ['moment','tip'], 2],
      ['챙겨 볼 준비 목록', ['tip','moment'], 0]
    ]},
    tech: {label:'펫테크 소식', defaults:['update','tip','compare'], plans:[
      ['새 기능 한눈에', ['update','tip'], 0],
      ['어떻게 쓰나요', ['tip','update'], 1],
      ['고를 때 볼 기준', ['compare','update'], 2]
    ]},
    breeding: {label:'브리딩 소식', defaults:['update','notice','join'], plans:[
      ['바뀐 점 먼저', ['update','notice'], 1],
      ['이번에 전할 이야기', ['notice','update'], 0],
      ['함께하는 방법', ['join','notice'], 2]
    ]},
    event: {label:'행사 소식', defaults:['date','place','join'], plans:[
      ['언제 어디서 하나요', ['date','place'], 1],
      ['가는 길과 현장', ['place','date'], 0],
      ['참여 방법부터', ['join','date'], 2]
    ]},
    adoption: {label:'유기견·입양 소식', defaults:['moment','audience','help'], plans:[
      ['어떤 친구인지 소개', ['moment','audience'], 2],
      ['가족이 되기 전에', ['audience','help'], 1],
      ['함께 도울 방법', ['help','moment'], 0]
    ]},
    local: {label:'동네·지자체 행사', defaults:['place','date','audience'], plans:[
      ['가까운 곳에서 만나요', ['place','date'], 1],
      ['날짜와 프로그램', ['date','place'], 0],
      ['누가 함께할 수 있나요', ['audience','place'], 2]
    ]},
    product: {label:'제품 홍보', defaults:['moment','compare','buy'], plans:[
      ['이럴 때 쓰는 제품', ['moment','compare'], 0],
      ['차이를 쉽게 비교', ['compare','moment'], 1],
      ['가격과 살 수 있는 곳', ['buy','compare'], 2]
    ]}
  };
  const styles = [
    {name:'장면부터 보여주기', why:'기억에 남는 장면으로 열고 뒤에서 정보를 전해요.', order:['moment','record','quote','notice','place','date','tip','join'], variant:0},
    {name:'필요한 정보부터', why:'날짜, 장소, 참여 방법 같은 내용을 먼저 찾을 수 있어요.', order:['date','place','join','tip','notice','record','quote','moment'], variant:1},
    {name:'사진 따라 읽기', why:'사진에 이야기를 맡기고 필요한 말만 곁들여요.', order:['moment','quote','record','notice','tip','join','date','place'], variant:2}
  ];
  const photoLayouts = [
    ['B03','B08','B77','B12'],
    ['B01','B24','B08','B37'],
    ['B06','B77','B34','B37']
  ];
  const get = id => document.getElementById(id);
  const fields = new Map();
  const topicButtons = new Map(), topicNotes = new Map();
  let selectedTopic = 'free';
  const chips = get('draftChips'), results = get('draftResults'), choices = get('draftChoices');
  const message = get('draftMessage');
  const writer = window.webkit?.messageHandlers?.feedWriter;
  const photos = [];
  let revision = 0, writing = false, choosing = false, generated = false;
  const titleField = document.createElement('label');
  const title = document.createElement('input');
  title.name = 'feed-title'; title.maxLength = 80; title.placeholder = '예: 이번 주에 전할 소식';
  titleField.append('피드 이름 (선택)', title);
  get('draftFields').append(titleField);

  for (const [key, idea] of Object.entries(ideas)) {
    const chip = makeChip(idea.label);
    const label = document.createElement('label');
    const input = document.createElement('textarea');
    input.name = key; input.rows = 2; input.maxLength = 400; input.placeholder = idea.example;
    label.hidden = true; label.append(idea.label + ' (선택)', input);
    fields.set(key, {chip, label, input});
    chips.append(chip); get('draftFields').append(label);
    chip.addEventListener('click', () => {
      chooseField(fields.get(key), label.hidden);
      refreshFields();
    });
  }

  for (const [key, topic] of Object.entries(topics)) {
    const chip = makeChip(topic.label, key === selectedTopic);
    chip.addEventListener('click', () => switchTopic(key));
    topicButtons.set(key, chip);
    get('draftTopics').append(chip);
  }

  function makeChip(label, pressed = false) {
    const chip = document.createElement('button');
    chip.type = 'button'; chip.className = 'draft-chip'; chip.textContent = label;
    chip.setAttribute('aria-label', label);
    chip.setAttribute('aria-pressed', String(pressed));
    return chip;
  }

  function chooseField(field, selected) {
    field.label.hidden = !selected;
    field.chip.setAttribute('aria-pressed', String(selected));
  }

  function refreshFields() {
    get('draftFields').hidden = [...fields.values()].every(field => field.label.hidden);
    refreshInput();
  }

  function switchTopic(key) {
    if (key === selectedTopic) return;
    const entries = [...fields].map(([id, field]) => [id, {selected:!field.label.hidden, value:field.input.value}]);
    topicNotes.set(selectedTopic, {title:title.value, message:message.value, fields:new Map(entries)});
    topicButtons.get(selectedTopic).setAttribute('aria-pressed', 'false');
    selectedTopic = key;
    topicButtons.get(key).setAttribute('aria-pressed', 'true');
    const previous = topicNotes.get(key);
    title.value = previous?.title || '';
    message.value = previous?.message || '';
    for (const [id, field] of fields) {
      const old = previous?.fields.get(id);
      field.input.value = old?.value || '';
      chooseField(field, old?.selected ?? topics[key].defaults.includes(id));
    }
    refreshFields();
  }

  function selectedKeys() {
    const checked = Object.keys(ideas).filter(key => !fields.get(key).label.hidden);
    const prose = message.value.trim();
    if (checked.length) return checked;
    if (!prose) return photos.length ? ['moment'] : [];
    const mentioned = Object.keys(ideas).filter(key => (ideas[key].cues || ideas[key].terms).some(word => prose.includes(word)));
    return mentioned.length ? mentioned : ['moment'];
  }

  function draftFor(style, selected, copy) {
    const prose = message.value.trim();
    const keys = [...new Set([...style.order, ...selected])].filter(key => selected.includes(key));
    const notes = keys.map(key => {
      const field = fields.get(key);
      const value = field.label.hidden ? '' : field.input.value.trim();
      return {label:ideas[key].label, value};
    });
    const lines = notes.flatMap(({label, value}) => {
      if (!value) return [];
      return ['기억할 장면','기록·결과','누군가의 한마디','알리고 싶은 소식','새로 달라진 점'].includes(label)
        ? [value] : [label + ' · ' + value];
    });
    const layout = photoLayouts[style.variant];
    const ids = photos.length
      ? photos.map((_, index) => index === 0 ? layout[0] : layout[1 + ((index - 1) % (layout.length - 1))])
      : keys.map(key => ideas[key].cards[style.variant]);
    if (copy) ids[0] = layout[0];
    return {
      name:title.value.trim() || style.name,
      ids,
      notes:ids.map((_, index) => notes[index] || null),
      message:prose,
      cover:copy?.cover || '',
      caption:copy?.caption || lines.join('\n\n')
    };
  }

  function stylesFor(selected) {
    const hasStory = ['moment','record','quote'].some(key => selected.includes(key));
    if (['free','event','local'].includes(selectedTopic) && /후기|열렸|진행했|진행됐|다녀왔/.test(message.value)) {
      return ['그날의 기록','함께 만든 자리','행사가 남긴 의미'].map((name, variant) => ({...styles[variant], name, why:''}));
    }
    const plans = topics[selectedTopic].plans;
    return plans?.map(([name, first, variant]) => ({
      name: selected.includes(first[0]) ? name : styles[variant].name,
      order:[...first, ...styles[variant].order], variant
    }))
      ?? (hasStory ? styles : [styles[1], styles[2], styles[0]]);
  }

  function showChoices(selected, written) {
    generated = Boolean(written);
    displayedKeys = [selectedTopic, photos.length, ...selected].join(',');
    const ordered = stylesFor(selected);
    choices.replaceChildren();
    get('draftChoiceStatus').textContent = '';
    const ranked = [];
    const previews = [];
    for (const [index, style] of ordered.entries()) {
      const copy = written?.[index];
      const draft = draftFor(style, selected, copy);
      ranked.push(...draft.ids);
      const card = document.createElement('article');
      card.className = 'draft-choice';
      const cover = new Image(576,720); cover.alt = ''; cover.src = feedCatalogById(draft.ids[0]).image;
      const body = document.createElement('div'); body.className = 'draft-choice-body';
      const heading = document.createElement('h3'); heading.textContent = style.name;
      const flow = document.createElement('p'); flow.className = 'draft-flow';
      flow.textContent = photos.length ? `사진 ${photos.length}장 · 피드 ${draft.ids.length}장` :
        draft.notes.filter(Boolean).map(note => note.label).join(' → ');
      const caption = document.createElement('p'); caption.className = 'draft-preview';
      caption.tabIndex = 0; caption.setAttribute('aria-label', '게시글 문구 미리보기');
      previews.push({style, copy, caption});
      const choose = document.createElement('button'); choose.type = 'button'; choose.className = 'pill';
      choose.textContent = '이 초안으로 만들기';
      choose.setAttribute('aria-label', style.name + ' 초안으로 만들기');
      choose.addEventListener('click', () => chooseDraft(choose, draftFor(style, selected, copy)));
      body.append(heading);
      if (style.why) {
        const description = document.createElement('p'); description.textContent = style.why; body.append(description);
      }
      body.append(flow);
      if (copy) {
        body.append(copyBlock('표지 문구', copy.cover));
        const label = document.createElement('strong'); label.className = 'draft-copy-label'; label.textContent = '인스타그램 본문';
        body.append(label);
      }
      body.append(caption, choose); card.append(cover, body); choices.append(card);
    }
    updatePreviews = () => {
      for (const {style, copy, caption} of previews) {
        const value = draftFor(style, selected, copy).caption;
        caption.hidden = !value;
        caption.textContent = copy ? value : value.replaceAll('\n\n', '\n');
      }
    };
    updatePreviews();
    const matching = cards.map(card => {
      const text = [card.title, card.use, card.fields].join(' ');
      const score = selected.filter(key => ideas[key].terms.some(word => text.includes(word))).length;
      return {id:card.id, score};
    }).filter(item => item.score).sort((a,b) => b.score - a.score);
    window.rankFeedCatalog([...ranked, ...matching.map(item => item.id)]);
    results.hidden = false;
  }

  function copyBlock(label, content) {
    const block = document.createElement('div'); block.className = 'draft-cover-copy';
    const heading = document.createElement('strong'); heading.className = 'draft-copy-label'; heading.textContent = label;
    const text = document.createElement('span'); text.textContent = content;
    block.append(heading, text);
    return block;
  }

  async function chooseDraft(button, draft) {
    if (choosing) return;
    const current = revision, selectedPhotos = photos.slice();
    choosing = true; button.disabled = true;
    try {
      await window.feedPhotoStore.save(selectedPhotos);
      if (current !== revision) return;
      draft.photos = selectedPhotos.map(entry => ({id:entry.id, name:entry.file.name}));
      window.openFeedSequence(draft);
    } catch {
      get('draftChoiceStatus').textContent = '사진을 작업실에 보관하지 못했어요. 다시 시도해 주세요.';
    } finally { choosing = false; button.disabled = false; }
  }

  function paintPhotos() {
    const list = get('draftPhotoList'); list.replaceChildren();
    list.hidden = !photos.length;
    for (const [index, entry] of photos.entries()) {
      const item = document.createElement('li');
      const thumbnail = new Image(52,52); thumbnail.src = entry.url; thumbnail.alt = entry.file.name;
      const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = '×';
      remove.setAttribute('aria-label', `${index + 1}번째 사진 빼기`);
      remove.addEventListener('click', () => {
        photos.splice(index, 1); URL.revokeObjectURL(entry.url);
        paintPhotos(); refreshInput();
        (list.children[Math.min(index, photos.length - 1)]?.querySelector('button') || get('draftPhotos')).focus();
      });
      item.append(thumbnail, remove); list.append(item);
    }
    get('draftPhotoStatus').textContent = photos.length ? `사진 ${photos.length}장을 골랐어요.` : '사진을 고르면 수에 맞춰 구성을 잡아요.';
  }

  const folderOrder = new Intl.Collator('ko', {numeric:true, sensitivity:'base'});
  function addPhotos(event) {
    const picker = event.target, folder = picker.id === 'draftPhotoFolder';
    const files = Array.from(picker.files);
    if (folder) files.sort((a,b) => folderOrder.compare(a.webkitRelativePath, b.webkitRelativePath));
    let skipped = 0;
    for (const file of files) {
      if (/^image\/(jpeg|png|webp|gif|avif|bmp)$/i.test(file.type)) photos.push({file, url:URL.createObjectURL(file)});
      else skipped += 1;
    }
    picker.value = '';
    paintPhotos(); refreshInput();
    if (skipped) status(folder ? `사진으로 열 수 없는 파일 ${skipped}개를 건너뛰었어요.` :
      '열 수 없는 파일은 제외했어요. JPG나 PNG로 바꾼 뒤 다시 골라 주세요.');
  }
  for (const id of ['draftPhotos','draftPhotoFolder']) get(id).addEventListener('change', addPhotos);
  paintPhotos();

  let displayedKeys = '';
  let updatePreviews = () => {};
  function status(text) {
    const node = get('draftStatus'); node.hidden = !text; node.textContent = text;
  }
  function refreshInput() {
    revision += 1;
    get('draftSubmit').textContent = message.value.trim() ? '초안 3개 만들기' : '추천 초안 보기';
    status(writing ? '초안을 쓰고 있어요…' : '');
    if (results.hidden) return;
    const selected = selectedKeys();
    if (generated || message.value.trim() || !selected.length) {
      results.hidden = true;
      window.rankFeedCatalog([]);
    } else if (displayedKeys !== [selectedTopic, photos.length, ...selected].join(',')) showChoices(selected);
    else updatePreviews();
  }
  get('draftForm').addEventListener('input', event => {
    if (event.target.type !== 'file') refreshInput();
  });
  get('draftForm').addEventListener('submit', async event => {
    event.preventDefault();
    if (writing) return;
    const selected = selectedKeys();
    if (!selected.length) {
      status('작업 요청을 적거나 담고 싶은 내용을 골라 주세요.');
      message.focus();
      return;
    }
    const request = message.value.trim();
    if (!request) {
      status(''); showChoices(selected); get('draftResultTitle').focus(); return;
    }
    if (!writer) { status('글 초안은 Mac 작업실에서 만들 수 있어요.'); return; }
    const current = revision;
    const submit = get('draftSubmit');
    writing = true; submit.disabled = true; status('초안을 쓰고 있어요…');
    const details = selected.map(key => ({label:ideas[key].label, value:fields.get(key).label.hidden ? '' : fields.get(key).input.value.trim()}));
    if (title.value.trim()) details.push({label:'피드 이름', value:title.value.trim()});
    try {
      const answer = await writer.postMessage({request, topic:topics[selectedTopic].label,
        details, angles:stylesFor(selected).map(style => style.name), photoCount:photos.length});
      if (revision !== current) return;
      if (answer?.error) { status(answer.error); return; }
      if (!Array.isArray(answer?.drafts) || answer.drafts.length !== 3) throw new Error('초안 누락');
      status(''); showChoices(selected, answer.drafts); get('draftResultTitle').focus();
    } catch {
      if (revision === current) status('초안을 만들지 못했어요. 다시 시도해 주세요.');
    } finally {
      writing = false; submit.disabled = false;
      if (revision !== current) status('내용이 바뀌었어요. 다시 초안을 만들어 주세요.');
    }
  });
})();
