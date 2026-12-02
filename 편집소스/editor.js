(() => {
  const dialog = document.createElement('dialog');
  dialog.className = 'feed-editor';
  dialog.setAttribute('aria-label', '피드 편집');
  dialog.innerHTML = `
    <div class="fe-head"><h2>피드 편집 <small class="fe-title"></small></h2><button class="fe-close" aria-label="편집 닫기">×</button></div>
    <div class="fe-body">
      <div class="fe-work">
        <p class="fe-hint">글자를 선택해 끌어 옮기고, 두 번 눌러 바로 수정하세요. 사진은 원하는 영역에 끌어놓을 수 있어요.</p>
        <div class="fe-stage" tabindex="0" aria-label="피드 미리보기. 선택한 글자는 방향키로 이동할 수 있습니다.">
          <canvas width="1080" height="1350"></canvas><div class="fe-select"></div>
          <textarea class="fe-inline" aria-label="문구 직접 수정"></textarea>
        </div>
      </div>
      <div class="fe-side">
        <section><h3>사진</h3><div class="fe-photos fe-list"></div><input class="fe-file fe-photo-file" type="file" accept="image/*"></section>
        <section><h3>문구</h3><p class="fe-draft-note" hidden></p><div class="fe-texts fe-list"></div>
          <label class="fe-field fe-text-field" hidden>선택한 문구<textarea class="fe-text-value" aria-label="선택한 문구 수정"></textarea></label>
          <button type="button" class="fe-button fe-use-note" hidden>선택한 문구에 초안 넣기</button>
          <p class="fe-note-status" role="status" hidden></p>
          <label class="fe-field fe-size-field" hidden>글자 크기 <span class="fe-size-value"></span><input class="fe-size" type="range" min="12" max="250" step="1" aria-label="글자 크기"></label>
        </section>
        <section><h3>저장</h3><div class="fe-actions">
          <button class="fe-button fe-primary fe-wide fe-export">이미지 저장</button>
          <button class="fe-button fe-save">편집 파일 저장</button><button class="fe-button fe-open">편집 파일 불러오기</button>
          <details class="fe-wide"><summary>디자인 메모</summary><button class="fe-button fe-memo">디자인 메모 복사</button>
          <textarea class="fe-memo-text" aria-label="복사할 디자인 메모" hidden readonly></textarea></details>
          <input class="fe-file fe-project-file" type="file" accept="application/json,.json">
        </div><p class="fe-status" aria-live="polite"></p></section>
      </div>
    </div>`;
  document.body.append(dialog);
  const q = selector => dialog.querySelector(selector);
  const canvas = q('canvas');
  const stage = q('.fe-stage');
  const marker = q('.fe-select');
  const inline = q('.fe-inline');
  const textValue = q('.fe-text-value');
  const size = q('.fe-size');
  const photoFile = q('.fe-photo-file');
  const projectFile = q('.fe-project-file');
  const status = q('.fe-status');
  let sequencePosition=null;
  let draftText='';
  const fileStem=()=> (sequencePosition ? String(sequencePosition).padStart(2,"0")+"-" : "")+"브리딩-"+card.id;
  let card, ops, bounds = [], selected = -1, pendingPhoto = -1, dirty = false;
  let paintQueue = Promise.resolve(), paintRevision = 0, drag = null, loadSerial = 0, photoSerial = {};
  let projectReadSerial = 0;
  const activeReads = new Set();
  let nativeDownload;
  const clone = value => JSON.parse(JSON.stringify(value));
  const say = (message, error = false) => { status.textContent = message; status.classList.toggle('error', error); };
  const isEditable = op => op && (op.type === 'photo' || op.type === 'text');
  const selectedOp = () => ops && ops[selected];
  function render() {
    const snapshot = ops.map(op => ({ ...op }));
    const snapshotCard = card, revision = ++paintRevision;
    paintQueue = paintQueue.catch(() => {}).then(async () => {
      if (revision !== paintRevision) return;
      const result = await window.paintFeed(canvas, snapshotCard, snapshot);
      if (revision === paintRevision) { bounds = result || []; placeMarker(); }
    });
    paintQueue.catch(error => say('미리보기를 불러오지 못했습니다. ' + error.message, true));
    return paintQueue;
  }
  function placeMarker() {
    const box = bounds[selected];
    if (!box || !isEditable(selectedOp())) { marker.style.display = 'none'; return; }
    marker.style.display = 'block';
    Object.assign(marker.style, {
      left: (box.x / 1080 * 100) + '%', top: (box.y / 1350 * 100) + '%',
      width: (box.w / 1080 * 100) + '%', height: (box.h / 1350 * 100) + '%'
    });
  }
  function list() {
    const photos = q('.fe-photos'), texts = q('.fe-texts');
    photos.replaceChildren(); texts.replaceChildren();
    let photoCount = 0, textCount = 0;
    ops.forEach((op, index) => {
      if (!isEditable(op)) return;
      const isPhoto = op.type === 'photo';
      const number = isPhoto ? ++photoCount : ++textCount;
      const button = document.createElement('button');
      button.type = 'button'; button.className = 'fe-layer'; button.dataset.index = index;
      button.setAttribute('aria-pressed', String(index === selected));
      const badge = document.createElement('b'); badge.textContent = isPhoto ? '사진 ' + number : '문구 ' + number;
      const label = document.createElement('span'); label.textContent = isPhoto ? '사진 선택 또는 교체' : (op.text || '(빈 문구)').replace(/\n/g, ' ');
      button.append(badge, label);
      button.addEventListener('click', () => {
        select(index);
        if (isPhoto) { pendingPhoto = index; photoFile.value = ''; photoFile.click(); }
      });
      (isPhoto ? photos : texts).append(button);
    });
    if (!photoCount) photos.innerHTML = '<p class="fe-empty">이 시안에는 사진을 넣는 자리가 없어요.</p>';
    if (!textCount) texts.innerHTML = '<p class="fe-empty">이 시안에는 문구를 넣는 자리가 없어요.</p>';
    const text = selectedOp()?.type === 'text' ? selectedOp() : null;
    q('.fe-text-field').hidden = !text;
    q('.fe-size-field').hidden = !text;
    q('.fe-use-note').hidden = !text || !draftText;
    if (text) {
      textValue.value = text.text;
      size.value = Math.max(12, Math.min(250, text.size || 48));
      q('.fe-size-value').textContent = Math.round(text.size || 48);
    }
    placeMarker();
  }
  function select(index) {
    if (!isEditable(ops[index])) return;
    finishInline();
    selected = index; list();
  }
  function finishInline() {
    if (inline.style.display !== 'block') return;
    if (selectedOp()?.type === 'text' && selectedOp().text !== inline.value) {
      selectedOp().text = inline.value; dirty = true; render();
    }
    inline.style.display = 'none';
    list();
  }
  function startInline() {
    const op = selectedOp(), b = bounds[selected];
    if (!op || op.type !== 'text' || !b) return;
    const r = stage.getBoundingClientRect();
    Object.assign(inline.style, {
      display: 'block', left: (b.x / 1080 * 100) + '%',
      top: (b.y / 1350 * 100) + '%', width: Math.max(60, b.w / 1080 * r.width) + 'px',
      height: Math.max(36, b.h / 1350 * r.height + 12) + 'px',
      fontSize: Math.max(12, op.size / 1080 * r.width) + 'px'
    });
    inline.value = op.text; inline.focus(); inline.select();
  }
  inline.addEventListener('input', () => {
    if (selectedOp()?.type !== 'text') return;
    selectedOp().text = inline.value; textValue.value = inline.value; dirty = true; render();
  });
  inline.addEventListener('blur', finishInline);
  inline.addEventListener('keydown', event => {
    if (event.key === 'Escape') { event.preventDefault(); finishInline(); stage.focus(); }
  });
  textValue.addEventListener('input', () => {
    if (selectedOp()?.type !== 'text') return;
    selectedOp().text = textValue.value; dirty = true;
    const button = q('.fe-texts [data-index="' + selected + '"] span');
    if (button) button.textContent = (textValue.value || '(빈 문구)').replace(/\n/g, ' ');
    render();
  });
  q('.fe-use-note').addEventListener('click', () => {
    const fitted = window.feedDraftTextSize(selectedOp(), draftText);
    const noteStatus = q('.fe-note-status');
    noteStatus.hidden = Boolean(fitted);
    if (!fitted) {
      noteStatus.textContent = '한 줄에 담기에는 길어요. 짧게 줄여 적어 주세요.';
      return;
    }
    selectedOp().size = fitted;
    textValue.value = draftText;
    textValue.dispatchEvent(new Event('input'));
    list();
    textValue.focus();
  });
  size.addEventListener('input', () => {
    if (selectedOp()?.type !== 'text') return;
    selectedOp().size = Number(size.value);
    q('.fe-size-value').textContent = size.value; dirty = true; render();
  });
  function canvasPoint(event) {
    const r = stage.getBoundingClientRect();
    return { x: (event.clientX - r.left) / r.width * 1080, y: (event.clientY - r.top) / r.height * 1350 };
  }
  function hit(point, type) {
    for (let i = ops.length - 1; i >= 0; i--) {
      const op = ops[i], box = bounds[i];
      if ((!type && !isEditable(op)) || (type && op.type !== type) || !box) continue;
      if (op.shape && !canvas.getContext('2d').isPointInPath(window.feedPhotoPath(op),point.x,point.y)) continue;
      if (point.x >= box.x && point.x <= box.x + box.w && point.y >= box.y && point.y <= box.y + box.h) return i;
    }
    return -1;
  }
  function movementLimits(op, box) {
    const left = box.x - op.x, right = box.x + box.w - op.x;
    const top = box.y - op.y, bottom = box.y + box.h - op.y;
    return { minX: -left, maxX: 1080 - right, minY: -top, maxY: 1260 - bottom };
  }
  function moveText(op, x, y, limits) {
    // A very large text box can exceed the safe area; keep its leading edge visible.
    op.x = Math.round(Math.max(limits.minX, Math.min(Math.max(limits.minX, limits.maxX), x)));
    op.y = Math.round(Math.max(limits.minY, Math.min(Math.max(limits.minY, limits.maxY), y)));
  }
  stage.addEventListener('pointerdown', event => {
    if (event.target === inline || event.button !== 0) return;
    const point = canvasPoint(event), index = hit(point);
    if (index < 0) return;
    select(index); stage.focus({ preventScroll: true });
    if (ops[index].type === 'text') {
      drag = { index, startX: point.x, startY: point.y, x: ops[index].x, y: ops[index].y, limits: movementLimits(ops[index], bounds[index]) };
      stage.setPointerCapture(event.pointerId);
    }
  });
  stage.addEventListener('pointermove', event => {
    if (!drag) return;
    const point = canvasPoint(event), op = ops[drag.index];
    moveText(op, drag.x + point.x - drag.startX, drag.y + point.y - drag.startY, drag.limits);
    dirty = true; render();
  });
  const endDrag = () => { drag = null; };
  stage.addEventListener('pointerup', endDrag); stage.addEventListener('pointercancel', endDrag);
  stage.addEventListener('dblclick', event => {
    const index = hit(canvasPoint(event), 'text');
    if (index >= 0) { select(index); startInline(); }
  });
  stage.addEventListener('keydown', event => {
    if (event.target === inline || selectedOp()?.type !== 'text') return;
    const deltas = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (event.key === 'Enter') { event.preventDefault(); startInline(); return; }
    if (!deltas[event.key]) return;
    event.preventDefault(); const [dx, dy] = deltas[event.key], step = event.shiftKey ? 10 : 1;
    if (!bounds[selected]) return;
    const op = selectedOp();
    moveText(op, op.x + dx * step, op.y + dy * step, movementLimits(op, bounds[selected]));
    dirty = true; render();
  });
  async function readPhoto(file, index, initial = false) {
    if (!file) {
      if (initial) say('보관한 사진을 찾지 못했어요. 이 장에서 사진을 다시 골라 주세요.', true);
      return;
    }
    if (ops[index]?.type !== 'photo') return;
    if (!/^image\/(jpeg|png|webp|gif|avif|bmp)$/i.test(file.type)) { say('JPG, PNG, WEBP 등 이미지 파일을 선택해 주세요.', true); return; }
    const editorSerial = loadSerial, serial = photoSerial[index] = (photoSerial[index] || 0) + 1;
    const photoIndices = ops.map((op, i) => op.type === 'photo' ? i : -1).filter(i => i >= 0);
    const detailIndex = card.id === 'B10' && index === photoIndices[0] ? photoIndices[1] : undefined;
    const detailSerial = detailIndex === undefined ? null : photoSerial[detailIndex] = (photoSerial[detailIndex] || 0) + 1;
    try {
      const data = await new Promise((resolve, reject) => {
        const reader = new FileReader(); reader.onload = () => resolve(reader.result); reader.onerror = () => reject(new Error('파일을 읽을 수 없습니다')); reader.readAsDataURL(file);
      });
      await new Promise((resolve, reject) => {
        const image = new Image(); image.onload = resolve; image.onerror = () => reject(new Error('이 이미지 형식은 브라우저에서 열 수 없습니다')); image.src = data;
      });
      if (editorSerial !== loadSerial || serial !== photoSerial[index]) return;
      ops[index].asset = data;
      if (detailIndex !== undefined && detailSerial === photoSerial[detailIndex]) {
        const detail = ops[detailIndex];
        detail.asset = data;
        detail.crop = [.47, .41, .41, .46];
      } else if (card.id === 'B10' && index === photoIndices[1]) {
        delete ops[index].crop;
      }
      if (!initial) { dirty = true; select(index); say('사진을 바꿨어요.'); }
      await render();
    } catch (error) {
      if (editorSerial === loadSerial && serial === photoSerial[index]) say('사진을 열지 못했어요. ' + error.message, true);
    }
  }
  function startPhotoRead(file, index, initial = false) {
    const openSerial = loadSerial, currentPhoto = photoSerial[index];
    const task = Promise.resolve(file).then(value => {
      if (openSerial === loadSerial && (!initial || currentPhoto === photoSerial[index])) return readPhoto(value, index, initial);
    }).catch(() => {
      if (openSerial === loadSerial) say('보관한 사진을 열지 못했어요. 이 장에서 사진을 다시 골라 주세요.', true);
    });
    activeReads.add(task);
    task.finally(() => activeReads.delete(task));
  }
  photoFile.addEventListener('change', () => startPhotoRead(photoFile.files[0], pendingPhoto));
  stage.addEventListener('dragover', event => { event.preventDefault(); stage.classList.add('dragover'); });
  stage.addEventListener('dragleave', () => stage.classList.remove('dragover'));
  stage.addEventListener('drop', event => {
    event.preventDefault(); stage.classList.remove('dragover');
    const index = hit(canvasPoint(event), 'photo');
    if (index < 0) { say('사진이 들어가는 영역에 놓아 주세요.', true); return; }
    startPhotoRead(event.dataTransfer.files[0], index);
  });
  function download(blob, name) {
    const native = Boolean(window.webkit?.messageHandlers?.feedDevelopment);
    if (native && nativeDownload) return Promise.resolve(false);
    const completion = native ? new Promise(resolve => { nativeDownload = resolve; }) : Promise.resolve(true);
    const url = URL.createObjectURL(blob), anchor = document.createElement('a');
    anchor.href = url; anchor.download = name; document.body.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    return completion;
  }
  window.feedDownloadFinished = success => {
    const complete = nativeDownload;
    nativeDownload = null;
    complete?.(success);
  };
  window.feedHasUnsavedWork = () => dialog.open && (dirty || activeReads.size > 0 || Boolean(nativeDownload));
  q('.fe-export').addEventListener('click', async () => {
    try {
      finishInline(); await Promise.all([...activeReads]); await render();
      const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
      if (!blob) throw new Error('이미지를 만들 수 없습니다');
      if (await download(blob, fileStem() + '.png')) say('이미지를 저장했어요.');
    } catch (error) { say('이미지 저장에 실패했어요. ' + error.message, true); }
  });
  q('.fe-save').addEventListener('click', async () => {
    finishInline(); await Promise.all([...activeReads]);
    const project = window.feedProjectFile.serialize(card, ops);
    if (await download(new Blob([project], { type: 'application/json' }), fileStem() + '-편집.json')) {
      if (project === window.feedProjectFile.serialize(card, ops)) dirty = false;
      say('편집 파일을 저장했어요.');
    }
  });
  q('.fe-memo').addEventListener('click', async () => {
    finishInline();
    const memo=window.feedFigmaMemo(card,ops), field=q('.fe-memo-text');
    try {
      await navigator.clipboard.writeText(memo); field.hidden=true; say('현재 문구와 위치를 복사했어요.');
    } catch {
      field.value=memo; field.hidden=false; field.focus(); field.select(); say('선택한 작업 메모를 복사하세요.');
    }
  });
  q('.fe-open').addEventListener('click', () => { projectFile.value = ''; projectFile.click(); });
  projectFile.addEventListener('change', async () => {
    const file = projectFile.files[0]; if (!file) return;
    const serial = loadSerial, readSerial = ++projectReadSerial;
    try {
      const parsed = JSON.parse(await file.text());
      const { loadedCard, restored } = await window.feedProjectFile.restore(parsed);
      if (serial !== loadSerial || readSerial !== projectReadSerial || !dialog.open) return;
      if (dirty && !confirm('현재 수정 내용을 바꿀까요? 저장하지 않은 내용은 사라집니다.')) return;
      ++loadSerial; card = loadedCard; ops = restored; selected = -1; dirty = false; photoSerial = {}; bounds = [];
      inline.style.display = 'none';
      q('.fe-memo-text').hidden=true;
      q('.fe-title').textContent = card.title;
      q('.fe-title').dataset.card = card.id;
      list(); await render(); say('편집 파일을 불러왔어요.');
    } catch (error) { if (serial === loadSerial && readSerial === projectReadSerial) say('편집 파일을 열지 못했어요. ' + error.message, true); }
  });
  function closeEditor() {
    finishInline();
    if (dirty && !confirm('편집한 내용을 저장하지 않고 닫을까요?')) return;
    ++loadSerial; dialog.close();
  }
  q('.fe-close').addEventListener('click', closeEditor);
  dialog.addEventListener('cancel', event => { event.preventDefault(); closeEditor(); });
  function setCover(cover) {
    const texts = ops.filter(op => op.type === 'text');
    const targets = [...texts].sort((a,b) => b.size - a.size).slice(0,2).sort((a,b) => a.y - b.y);
    for (const op of texts) op.text = '';
    const lines = cover.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
    const words = lines[0]?.split(/\s+/) || [];
    if (lines.length === 1 && lines[0].length > 11 && words.length > 1 && targets.length > 1) {
      const middle = Math.ceil(words.length / 2);
      lines.splice(0, 1, words.slice(0,middle).join(' '), words.slice(middle).join(' '));
    }
    for (const [i, target] of targets.entries()) {
      target.text = i === targets.length-1 ? lines.slice(i).join(' ') : lines[i] || '';
      if (target.text) target.size = window.feedDraftTextSize(target, target.text) || 12;
    }
  }
  window.openFeedEditor = async (selectedCard, context = {}) => {
    if (!window.feedScenes?.cards[selectedCard.id]) throw new Error('시안을 찾을 수 없어요.');
    if (dialog.open) {
      if (dirty && !confirm('편집한 내용을 저장하지 않고 다른 시안을 열까요?')) return;
      dialog.close();
    }
    sequencePosition = context.position || null;
    ++loadSerial; card = selectedCard; ops = clone(window.feedScenes.cards[card.id]);
    selected = -1; dirty = false; photoSerial = {}; bounds = []; say('');
    q('.fe-memo-text').hidden=true;
    q('.fe-title').textContent = card.title;
    q('.fe-title').dataset.card = card.id;
    const note = q('.fe-draft-note');
    draftText = context.note?.value || '';
    q('.fe-note-status').hidden = true;
    note.hidden = !context.note;
    note.textContent = context.note ? [context.note.label, context.note.value].filter(Boolean).join(' · ') : '';
    if (context.cover) setCover(context.cover);
    list(); dialog.showModal();
    if (context.photo) startPhotoRead(window.feedPhotoStore.read(context.photo.id), ops.findIndex(op => op.type === 'photo'), true);
    await render();
  };
})();
