'use strict';
const cards = JSON.parse(document.getElementById('data').textContent), refs = JSON.parse(document.getElementById('refs').textContent);
window.feedCatalogById = id => cards.find(card => card.id === id);
const $ = s => document.querySelector(s), key = 'breeding.feed.catalog.v1.saved';
let savedOnly = false, active = null, opener = null;
const route = new URLSearchParams(location.search);
const desktop = window.webkit?.messageHandlers?.feedDevelopment;
let requestTimer;
window.feedOpenCard = () => active?.id || '';
let recommended = new Map();
window.rankFeedCatalog = ids => {
    recommended = new Map([...new Set(ids)].map((id, index) => [id, index]));
    render();
};
for (const n of [...new Set(cards.map(c => c.count))].sort((a, b) => a - b))
    $('#photo').add(new Option('사진 ' + n + '장', String(n)));
let saved = new Set();
try {
    const list = JSON.parse(localStorage.getItem(key) || '[]');
    if (Array.isArray(list))
        saved = new Set(list.filter(id => cards.some(c => c.id === id)));
}
catch { }
const escapeText = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
function cardMarkup(card) {
    const chosen = saved.has(card.id);
    return `<article class="card" data-id="${card.id}">
        <button class="thumb" data-open aria-label="${card.title} 크게 보기">
            <img loading="lazy" width="576" height="720" src="${card.image}" alt="">
        </button>
        <div class="meta">사진 ${card.count}장</div>
        <button class="cardTitle" data-open>${card.title}</button>
        <button class="save" data-save aria-label="${card.title} 후보 ${chosen ? '빼기' : '담기'}"
                aria-pressed="${chosen}"><span class="bookmark" aria-hidden="true"></span></button>
    </article>`;
}
function matchesFilters(card, query, photoCount) {
    const text = [card.id, card.title, card.use, card.fields].join(' ').toLowerCase();
    return (!savedOnly || saved.has(card.id))
        && (!photoCount || card.count === Number(photoCount)) && text.includes(query);
}
function render() {
    const query = $('#query').value.trim().toLowerCase();
    const photoCount = $('#photo').value;
    const shown = cards.filter(card => matchesFilters(card, query, photoCount));
    if (!savedOnly && recommended.size) shown.sort((a, b) =>
        (recommended.get(a.id) ?? cards.length) - (recommended.get(b.id) ?? cards.length));
    $('#savedBtn').setAttribute('aria-pressed', String(savedOnly));
    $('#savedText').textContent = '담은 후보 ' + saved.size;
    const order = !savedOnly && recommended.size ? ' · 어울리는 순' : '';
    $('#listTitle').innerHTML = (savedOnly ? '담은 후보' : '전체 시안') + ' <span>' + shown.length + '개' + order + '</span>';
    $('#copy').hidden = !savedOnly || !saved.size;
    $('#grid').innerHTML = shown.map(cardMarkup).join('');
    $('#empty').hidden = !!shown.length;
    $('#empty h3').textContent = savedOnly && !saved.size
        ? '아직 담은 후보가 없어요.' : '이 조건에 맞는 시안이 없어요.';
}
function toggle(card) {
    if (saved.has(card.id)) saved.delete(card.id);
    else saved.add(card.id);
    try {
        localStorage.setItem(key, JSON.stringify([...saved]));
    } catch {
        $('#status').textContent = '현재 창에서만 후보를 보관할 수 있습니다. 후속 작업에는 후보 목록을 복사하세요.';
    }
    render();
    if (active) saveDetailLabel();
}
function saveDetailLabel() {
    const isSaved = saved.has(active.id);
    $('#detailSave').textContent = isSaved ? '후보에서 빼기' : '후보에 담기';
    $('#detailSave').setAttribute('aria-pressed', String(isSaved));
}
function anchor(ref) {
    const link = document.createElement('a');
    link.href = ref.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = ref.author + ' · ' + ref.title;
    return link;
}
function showCard(card) {
    active = card;
    opener = card.id;
    $('#dMeta').textContent = '사진 ' + card.count + '장';
    $('#dImg').src = card.image;
    $('#dImg').alt = card.title + ' 예시';
    $('#dTitle').textContent = card.title;
    $('#dUse').textContent = card.use;
    $('#dFields').textContent = card.fields;
    const ref = refs.find(item => item.key === card.ref);
    $('#dRef').replaceChildren(ref ? anchor(ref) : document.createTextNode('브리딩 자체 편집안'));
    if (card.sourceNote || ref?.note) {
        $('#dRef').append(document.createElement('br'), document.createTextNode(card.sourceNote || ref.note));
    }
    saveDetailLabel();
    $('#fallbackCopy').hidden = true;
    showCraft(card);
    $('#briefArea').open = false;
    $('#detail').showModal();
    $('#detail').scrollTop = 0;
    if (desktop) {
        $('#requestStatus').textContent = '';
        clearInterval(requestTimer);
        updateDevelopmentStatus();
        requestTimer = setInterval(updateDevelopmentStatus, 2000);
    }
}
$('#openEditor').addEventListener('click', () => {
    const card = active;
    $('#detail').close();
    window.openFeedEditor(card);
});
$('#grid').addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    const card = cards.find(item => item.id === button.closest('article').dataset.id);
    if (button.hasAttribute('data-save')) {
        toggle(card);
        document.querySelector('[data-id="' + card.id + '"] [data-save]')?.focus();
    } else {
        showCard(card);
    }
});
$('#query').addEventListener('input', render);
$('#photo').addEventListener('change', render);
function clearFilters() { $('#query').value = ''; $('#photo').value = ''; }
$('.draft-form-actions a').addEventListener('click', () => {
    savedOnly = false; clearFilters(); render();
});
$('#savedBtn').onclick = () => { savedOnly = !savedOnly; clearFilters(); render(); };
$('#reset').onclick = () => { clearFilters(); savedOnly = false; render(); };
$('#detailSave').onclick = () => toggle(active);
document.querySelectorAll('#detail,#sources').forEach(dialog => {
    dialog.querySelector('.close').onclick = () => dialog.close();
    dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
});
$('#detail').addEventListener('close', () => {
    clearInterval(requestTimer);
    const previous = document.querySelector('[data-id="' + opener + '"] [data-open]');
    if (previous) previous.focus();
    else $('#savedBtn').focus();
    active = null;
});
async function updateDevelopmentStatus() {
    const card = active?.id;
    if (!card) return;
    try {
        const result = await desktop.postMessage({action: 'status'});
        if (active?.id !== card) return;
        const button = $('#askCodex');
        if (!button.dataset.sending) button.disabled = Boolean(result.busy);
        $('#requestStatus').textContent = result.message && (result.card === card || result.busy) ? result.message : '';
    } catch {
        if (active?.id === card) $('#requestStatus').textContent = '작업 상태를 확인할 수 없습니다.';
    }
}
if (desktop) {
    $('#desktopRequest').hidden = false;
    $('#askCodex').onclick = async () => {
        const card = active?.id;
        if (!card) return;
        const request = window.prompt('이 시안의 어떤 부분을 바꾸면 좋을까요?', '')?.trim();
        if (!request) return;
        const button = $('#askCodex');
        button.disabled = true;
        button.dataset.sending = 'true';
        try {
            const result = await desktop.postMessage({action: 'send', card, request});
            if (active?.id === card) $('#requestStatus').textContent = result.message;
        } catch (error) {
            if (active?.id === card) $('#requestStatus').textContent = String(error);
        } finally {
            delete button.dataset.sending;
            button.disabled = false;
        }
    };
}
$('#copy').onclick = async () => {
    const value = cards.filter(card => saved.has(card.id))
        .map(card => card.id + ' · ' + card.title + ' (사진 ' + card.count + '장)')
        .join('\n');
    try {
        await navigator.clipboard.writeText(value);
        $('#status').textContent = '후보 목록을 복사했습니다.';
    } catch {
        window.prompt('후보 목록을 복사하세요.', value);
    }
};
const recent = refs.filter(r => r.new);
$('#researchScope').textContent = '기존 게시물 ' + refs.filter(r => !r.new).length + '개와 추가 사례 ' + recent.length + '개를 비교했습니다. 시안은 교체할 사진 자리를 표시합니다.';
$('#oldSourcesLabel').textContent = '이전 조사 ' + refs.filter(r => !r.new).length + '개 보기';
for (const r of refs) {
    const li = document.createElement('li');
    li.append(anchor(r));
    if (r.note) {
        const note = document.createElement('small');
        note.textContent = r.note;
        li.append(note);
    }
    $(r.new ? '#newSources' : '#oldSources').append(li);
}
function showCraft(c) {
    document.querySelector('#copySample').textContent = c.copyLines.join('\n') || '사진만 사용하거나 원하는 문구를 입력하세요.';
    document.querySelector('#focusPhrase').textContent = c.emphasis || '자유 입력';
    document.querySelector('#writeRule').textContent = c.recipe;
    document.querySelector('#layerRows').replaceChildren();
    for (const l of c.layers) {
        const row = document.createElement('tr');
        for (const v of [l.text, l.font + ' ' + l.weight, l.size + ' / ' + l.leading, l.align + ' · ' + l.color, '(' + l.x + ', ' + l.y + ') · ' + l.w]) {
            const td = document.createElement('td');
            td.textContent = v;
            row.append(td);
        }
        document.querySelector('#layerRows').append(row);
    }
    document.querySelector('#logoRule').textContent = '서명  ' + logoRule();
    document.querySelector('#fadeRule').textContent = c.fade ? fadeSpec(c) : '';
    document.querySelector('#layerDetail').open = false;
    document.querySelector('#briefStatus').textContent = '';
}
async function copyBrief() {
    const value = handoff(active);
    try {
        await navigator.clipboard.writeText(value);
        $('#briefStatus').textContent = '작업 메모를 복사했습니다.';
    } catch {
        const box = $('#fallbackCopy');
        box.hidden = false;
        box.value = value;
        box.focus();
        box.select();
        $('#briefStatus').textContent = '선택한 메모를 복사하세요.';
    }
}
$('#copyBrief').onclick = copyBrief;
document.addEventListener('DOMContentLoaded', () => {
    const detail = window.feedCatalogById(route.get('detail'));
    if (detail) { showCard(detail); return; }
    const linked = window.feedCatalogById(route.get('template'));
    if (linked) window.openFeedEditor(linked);
});
$('#sourceBtn').onclick = () => $('#sources').showModal();
render();
