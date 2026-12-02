/* The editor, catalog previews and PNG download use the same 1080 × 1350 scene. */
(() => {
  'use strict';
  const width = 1080, height = 1350;
  const images = new Map();
  const fontReady = new Map();
  const markBox = Object.freeze({x:420, y:1260, w:240, h:52});
  window.feedMarkBox = markBox;

  function loadImage(src) {
    if (!images.has(src)) {
      const image = new Image();
      image.src = src;
      const ready = image.decode().then(() => image).catch(error => { images.delete(src); throw error; });
      images.set(src, ready);
      if (images.size > 48) images.delete(images.keys().next().value);
    }
    return images.get(src);
  }
  function fontFor(op) {
    if (op.font === 'Gmarket Sans TTF') return (op.weight === 'Bold' ? '700 ' : '500 ') + op.size + 'px FeedGmarket, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif';
    return (op.weight === 'Italic' ? 'italic ' : '') + op.size + 'px "' + op.font + '", serif';
  }
  window.feedDraftTextSize = (op, text) => {
    if (text.includes('\n')) return null;
    const ctx = document.createElement('canvas').getContext('2d');
    ctx.font = fontFor(op);
    const width = Math.max(1, ctx.measureText(text).width);
    // Keep pasted draft copy on one line so it cannot cover the next line of the template.
    const size = Math.floor(Math.min(op.size, op.size * op.w / width));
    return size >= Math.min(op.size, 18) ? size : null;
  };
  function readyFont(op) {
    const family = fontFor({...op, size:32});
    if (!fontReady.has(family)) fontReady.set(family, document.fonts.load(family, '가Breeding').catch(() => []));
    return fontReady.get(family);
  }
  function fillRect(ctx, x, y, w, h, r, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, Math.min(r || 0, h/2, w/2));
    ctx.fill();
  }
  function drawText(ctx, op, original) {
    ctx.font = fontFor(op);
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    // Each saved newline is deliberate. A longer replacement wraps in its text column.
    if (!op.text) return {x:op.x,y:op.y,w:op.w,h:op.size};
    const padX = op.bubble?.padX || 0, padY = op.bubble?.padY || 0;
    const limit = Math.max(op.size, op.bubble ? Math.min(width - 2*padX, Math.max(op.w, width - op.x - padX - 18)) : op.w);
    const unchangedCopy = op.text && original?.ink && original.text === op.text;
    const lines = [];
    for (const paragraph of op.text.split('\n')) {
      let line = '';
      for (const char of paragraph) {
        if (!unchangedCopy && line && ctx.measureText(line + char).width > limit + op.size * .12) {
          lines.push(line.trimEnd());
          line = '';
        }
        if (line || char !== ' ') line += char;
      }
      lines.push(line);
    }
    const lineGap = Math.max(op.size * 1.08, op.leading || 0);
    const runs = lines.map((line,i) => {
      const m = ctx.measureText(line);
      const naturalWidth = Math.max(1,m.actualBoundingBoxLeft + m.actualBoundingBoxRight);
      const naturalHeight = Math.max(1,m.actualBoundingBoxAscent + m.actualBoundingBoxDescent);
      // Pillow and browser shapers differ in side bearings. Match the saved visible
      // dimensions for original copy, while measuring newly typed text in the browser.
      const ratio = unchangedCopy ? op.size / original.size : 1;
      const inkWidth = unchangedCopy ? (original.ink[2]-original.ink[0])*ratio : naturalWidth;
      const inkHeight = unchangedCopy ? (original.ink[3]-original.ink[1])*ratio : naturalHeight;
      const sx = inkWidth/naturalWidth, sy = inkHeight/naturalHeight;
      const inkX = op.align === '가운데' ? op.x + (op.w-inkWidth)/2 : op.align === '오른쪽' ? op.x + op.w - inkWidth : op.x;
      const top = op.y + i * lineGap;
      return {line, inkX, top, width:inkWidth, height:inkHeight, sx, sy, x:inkX + sx*m.actualBoundingBoxLeft, y:top + sy*m.actualBoundingBoxAscent};
    });
    const x = Math.min(...runs.map(r => r.inkX)), right = Math.max(...runs.map(r => r.inkX + r.width));
    const bottom = Math.max(...runs.map(r => r.top + r.height));
    const bounds = {x:x-padX, y:op.y-padY, w:Math.max(right-x, op.text ? 1 : op.size/2)+padX*2, h:Math.max(bottom-op.y, op.text ? 1 : op.size)+padY*2};
    if (op.bubble) fillRect(ctx, bounds.x,bounds.y,bounds.w,bounds.h,op.bubble.r,op.bubble.bg);
    ctx.fillStyle = op.color;
    for (const run of runs) {
      ctx.save(); ctx.translate(run.x, run.y); ctx.scale(run.sx, run.sy);
      ctx.fillText(run.line,0,0); ctx.restore();
    }
    return bounds;
  }
  // One path defines both the visible crop and the drop target, even where two photos overlap.
  window.feedPhotoPath = op => {
    const {x,y,w,h}=op, path=new Path2D();
    if(op.shape==='circle'){
      path.ellipse(x+w/2,y+h/2,w/2,h/2,0,0,2*Math.PI);
    }else{
      const left=op.shape==='diagonal-left';
      path.moveTo(x+w*.26,y);
      path.lineTo(x+w*(left?0:1),y);
      path.lineTo(x+w*(left?0:1),y+h);
      path.lineTo(x+w*.72,y+h);
      path.closePath();
    }
    return path;
  };
  function drawPhoto(ctx, op, image, placeholder) {
    const [nx,ny,nw,nh] = op.crop || [0,0,1,1];
    const iw=image.naturalWidth*nw, ih=image.naturalHeight*nh;
    // Frame each subject inside its own half before the shared diagonal is clipped.
    const left=op.shape==='diagonal-left', right=op.shape==='diagonal-right';
    const x=op.x+(right?op.w*.26:0), w=op.w*(left?.72:right?.74:1);
    const factor=Math.max(w/iw,op.h/ih), sw=w/factor, sh=op.h/factor;
    const focus=left?.24/.72:right?(.76-.26)/.74:.5;
    const cropX=left||right?Math.max(0,Math.min(iw-sw,iw*(op.cx??.5)-sw*focus)):(iw-sw)*(op.cx??.5);
    const sx=image.naturalWidth*nx+cropX, sy=image.naturalHeight*ny+(ih-sh)*(op.cy ?? .5);
    if(op.shape){ctx.save();ctx.clip(window.feedPhotoPath(op));}
    if (placeholder) {
      const colors=['#D4E1D5','#B4CAC2','#DFD8C7','#B9C8D3'];
      ctx.fillStyle=colors[(placeholder-1)%colors.length];
      ctx.fillRect(op.x,op.y,op.w,op.h);
      const position=op.shape==='diagonal-left'?.23:op.shape==='diagonal-right'?.78:.5;
      const fontSize=Math.min(38,op.h*.15,op.w*.14);
      ctx.font='500 '+fontSize+'px system-ui, sans-serif';
      ctx.fillStyle='#43584D';ctx.textAlign='center';ctx.textBaseline='middle';
      ctx.fillText('사진 '+placeholder,op.x+op.w*position,op.y+op.h*.5);
    } else {
      ctx.drawImage(image,sx,sy,sw,sh,x,op.y,w,op.h);
    }
    if(op.shape)ctx.restore();
    return {x:op.x,y:op.y,w:op.w,h:op.h};
  }
  window.paintFeed = async (canvas, card, ops) => {
    const scene = window.feedScenes;
    const loaded = await Promise.all(ops.map(op => op.type === 'photo' ? loadImage(scene.assets[op.asset] ?? op.asset) : op.type === 'text' ? readyFont(op) : null));
    const logo = await loadImage(scene.logo);
    if (canvas.width !== width || canvas.height !== height) { canvas.width = width; canvas.height = height; }
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = card.bg;
    ctx.fillRect(0,0,width,height);
    const original = card.legacy ? window.feedLegacyV1.cards[card.id] : scene.cards[card.id];
    const bounds = ops.map((op,i) => {
      if (op.type === 'photo') {
        const placeholder=card.edition==='expanded' && /^slot\d+$/.test(op.asset) ? Number(op.asset.slice(4)) : 0;
        return drawPhoto(ctx, op, loaded[i], placeholder);
      }
      if (op.type === 'text') return drawText(ctx, op, original[i]);
      if (op.type === 'rect') fillRect(ctx,op.x,op.y,op.w,op.h,op.r,op.color);
      if (op.type === 'line') {
        ctx.beginPath(); ctx.moveTo(op.x,op.y); ctx.lineTo(op.x2,op.y2);
        ctx.strokeStyle = op.color; ctx.lineWidth = op.width; ctx.stroke();
      }
      if (op.type === 'poly') {
        ctx.beginPath(); op.points.forEach(([x,y],j) => j ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
        ctx.closePath(); ctx.fillStyle=op.color; ctx.fill();
      }
      if (op.type === 'fade') {
        const gradient=ctx.createLinearGradient(0,op.top ? op.y+op.h : op.y,0,op.top ? op.y : op.y+op.h);
        gradient.addColorStop(0,'rgba(11,27,23,0)'); gradient.addColorStop(.5,'rgba(11,27,23,.46)'); gradient.addColorStop(1,'rgba(11,27,23,.8)');
        ctx.fillStyle=gradient; ctx.fillRect(op.x,op.y,op.w,op.h);
      }
      return null;
    });
    ctx.drawImage(logo, markBox.x,markBox.y,markBox.w,markBox.h);
    return bounds;
  };
})();
