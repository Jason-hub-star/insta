const gradientRule = '사진 위 그라디언트 · Y 642부터 1229까지 #0B1B17, 불투명도 0% → 80%.';
function logoRule() {
    const {x, y, w, h} = window.feedMarkBox;
    return '피드당 1개 · 프레임 하단 중앙 · X ' + x + ' Y ' + y
        + ' · ' + w + ' × ' + h + 'px · 브리딩 초록 #00CC55 · 투명 배경';
}
function fadeSpec(c) {
    if (!c.sourceSet)
        return gradientRule;
    return window.feedScenes.cards[c.id].filter(op => op.type === 'fade').map(fade => {
        const a = Math.round(fade.y), b = Math.round(fade.y + fade.h);
        return '사진 위 그라디언트 · Y ' + (fade.top ? b : a) + '에서 ' + (fade.top ? a : b) + '까지 #0B1B17, 불투명도 0% → 80%.';
    }).join(' / ');
}
function layerSpec(l) {
    return l.text + '  |  ' + l.font + ' ' + l.weight + ' · ' + l.size + 'px / 행간 ' + l.leading + 'px / 자간 0% · ' + l.align + ' · ' + l.color + ' · X ' + l.x + ' Y ' + l.y + ' W ' + l.w;
}
function handoff(c, edited) {
    if (edited) {
        const layers = edited.filter(op => op.type === 'text');
        const emphasisIndex = c.layers.findIndex(layer => layer.text === c.emphasis);
        c = { ...c, layers, photos: edited.filter(op => op.type === 'photo'), copyLines: layers.slice(0, 2).map(op => op.text), emphasis: layers[emphasisIndex]?.text || '' };
    }
    const ref = refs.find(r => r.key === c.ref);
    const parts = [c.id + ' ' + c.title, '프레임 1080 × 1350 · 바탕 ' + c.bg, '문구', ...c.copyLines, '강조할 문구  ' + c.emphasis, '새 사진에 쓸 때  ' + c.recipe, '텍스트 레이어 (시안의 줄바꿈 기준)', ...c.layers.map(layerSpec), '사진', ...c.photos.map((p, i) => '사진 ' + (i + 1) + ' · X ' + p.x + ' Y ' + p.y + ' W ' + p.w + ' H ' + p.h + (p.shape ? ' · 마스크 ' + ({ 'circle': '원형', 'diagonal-left': '대각선 왼쪽', 'diagonal-right': '대각선 오른쪽' }[p.shape]) : '')), '서명  ' + logoRule()];
    for (const op of (edited || window.feedScenes.cards[c.id]).filter(op => op.bubble))
        parts.push('말풍선  ' + op.text + ' · 바탕 ' + op.bubble.bg + ' · 좌우 여백 ' + op.bubble.padX + ' · 위아래 여백 ' + op.bubble.padY + ' · 모서리 ' + op.bubble.r);
    if (c.sourceNote)
        parts.push('원본에서 가져온 배치  ' + c.sourceNote);
    if (c.fade)
        parts.push(fadeSpec(c));
    parts.push('좌표 단위는 px. Y는 보이는 글자의 위쪽이므로 글꼴에 따라 Figma 텍스트 박스 위치를 눈으로 맞춘다.', '원본 사진과 문구·로고는 각각 별도 레이어로 둔다.');
    if (ref)
        parts.push('구성 참고  ' + ref.author + ' · ' + ref.title + ' ' + ref.url);
    return parts.join('\n');
}
window.feedFigmaMemo = handoff;
