/* Project files keep their existing versioned format and are validated before the editor replaces its state. */
(() => {
  'use strict';
  function serializeProject(card, ops) {
    return JSON.stringify({
      format: 'breeding-feed-project',
      version: card.legacy ? 1 : 2,
      template: card.id,
      ops
    });
  }
  let legacyRequest;
  function legacyScenes() {
    if (!legacyRequest) legacyRequest = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = '편집소스/legacy-v1.js';
      script.onload = () => resolve(window.feedLegacyV1);
      script.onerror = () => { legacyRequest = null; script.remove(); reject(new Error('이전 편집 파일을 열려면 도감 옆에 편집소스 폴더가 있어야 합니다.')); };
      document.head.append(script);
    });
    return legacyRequest;
  }
  async function restoreProject(parsed) {
    if (!parsed || parsed.format !== 'breeding-feed-project' || ![1,2].includes(parsed.version) ||
        typeof parsed.template !== 'string' || !Array.isArray(parsed.ops)) {
      throw new Error('브리딩 편집 파일을 선택해 주세요.');
    }
    const catalogCard = window.feedCatalogById(parsed.template);
    const legacy = parsed.version === 1;
    const scene = legacy ? await legacyScenes() : window.feedScenes;
    const original = scene.cards[parsed.template];
    const loadedCard = catalogCard && (legacy ? {...catalogCard, legacy:true} : catalogCard);
    if (!original || !loadedCard) throw new Error('저장된 템플릿을 찾을 수 없습니다.');
    if (parsed.ops.length !== original.length || parsed.ops.some((item, i) => !item || item.type !== original[i].type)) {
      throw new Error('편집 파일의 구성을 확인해 주세요.');
    }
    const imageData = new Set();
    const restored = original.map((base, i) => {
      const source = parsed.ops[i];
      const result = { ...base };
      if (base.type === 'text') {
        if (typeof source.text !== 'string' || source.text.length > 3000 ||
            !Number.isFinite(source.x) || source.x < -1080 || source.x > 2160 ||
            !Number.isFinite(source.y) || source.y < -1350 || source.y > 2700 ||
            !Number.isFinite(source.size) || source.size < 12 || source.size > 250) {
          throw new Error('문구의 내용이나 위치가 올바르지 않습니다.');
        }
        result.text = source.text; result.x = source.x; result.y = source.y; result.size = source.size;
      }
      if (base.type === 'photo') {
        if (typeof source.asset !== 'string') throw new Error('사진을 확인할 수 없습니다.');
        const known = Object.hasOwn(scene.assets, source.asset);
        const localData = /^data:image\/(jpeg|png|webp|gif|avif|bmp);base64,[a-z0-9+/]+={0,2}$/i.test(source.asset);
        if (!known && !localData) throw new Error('사진은 편집 파일에 포함된 이미지여야 합니다.');
        if (localData) imageData.add(source.asset);
        result.asset = legacy && known ? scene.assets[source.asset] : source.asset;
        if ('crop' in source) {
          const crop = source.crop;
          if (!Array.isArray(crop) || crop.length !== 4 || crop.some(v => !Number.isFinite(v) || v < 0 || v > 1) ||
              crop[2] <= 0 || crop[3] <= 0 || crop[0] + crop[2] > 1 || crop[1] + crop[3] > 1) {
            throw new Error('사진의 확대 영역이 올바르지 않습니다.');
          }
          result.crop = crop.slice();
        } else delete result.crop;
      }
      return result;
    });
    await Promise.all([...imageData].map(async src => {
      const image = new Image(); image.src = src;
      try { await image.decode(); } catch { throw new Error('사진을 열 수 없습니다.'); }
    }));
    const detached = document.createElement('canvas');
    detached.width = 1080; detached.height = 1350;
    await window.paintFeed(detached, loadedCard, restored);
    return { loadedCard, restored };
  }
  window.feedProjectFile = Object.freeze({ serialize: serializeProject, restore: restoreProject });
})();
