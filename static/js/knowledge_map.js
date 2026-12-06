function initMap() {
const nodesDataEl = document.getElementById('nodes-data');
const linksDataEl = document.getElementById('links-data');
if (!nodesDataEl || !linksDataEl) return;
  const NODES = JSON.parse(nodesDataEl.textContent);
  const LINKS = JSON.parse(linksDataEl.textContent);
  const svg = document.getElementById('map-svg');
  const viewport = document.getElementById('viewport');
  const edgesG = document.getElementById('edges');
  const nodesG = document.getElementById('nodes');
  const wrapper = document.getElementById('map-wrapper');

  let scale = 1, tx = 0, ty = 0;
  const positions = {};
  const radius = 22;
  const n = NODES.length;
  NODES.forEach((node, i) => {
    const angle = (i / Math.max(n, 1)) * 2 * Math.PI;
  const r = Math.min(105, Math.max(70, n * 22));
  positions[node.id] = { x: 400 + r * Math.cos(angle), y: 190 + r * Math.sin(angle) };
  });

  let selectedId = null;

  function transform() {
    viewport.setAttribute('transform', `translate(${tx},${ty}) scale(${scale})`);
  }

  function centerView() {
    if (NODES.length === 0) return;
    const xs = NODES.map(nd => positions[nd.id].x);
    const ys = NODES.map(nd => positions[nd.id].y);
    const minX = Math.min(...xs) - radius - 60;
    const maxX = Math.max(...xs) + radius + 60;
    const minY = Math.min(...ys) - radius - 70;
    const maxY = Math.max(...ys) + radius + 70;
    const contentW = maxX - minX;
    const contentH = maxY - minY;
    const w = wrapper.clientWidth || 800;
    const h = wrapper.clientHeight || 420;
    if (NODES.length === 1 || contentW === 0 || contentH === 0) {
      scale = 1;
    } else {
      scale = Math.min(Math.max(0.45, Math.min((w) / contentW, (h) / contentH)), 1.25);
    }
    const cx = (minX + maxX) / 2;
    const cy = (minY + maxY) / 2;
    tx = w / 2 - cx * scale;
    ty = h / 2 - cy * scale;
    transform();
  }

  function drawEdges() {
    edgesG.innerHTML = '';
    LINKS.forEach(l => {
      const s = positions[l.source], t = positions[l.target];
      if (!s || !t) return;
      const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('x1', s.x); line.setAttribute('y1', s.y);
      line.setAttribute('x2', t.x); line.setAttribute('y2', t.y);
      line.setAttribute('stroke', '#c4b5fd'); line.setAttribute('stroke-width', '2');
      line.setAttribute('marker-end', 'url(#arrow)');
      line.setAttribute('data-source', l.source); line.setAttribute('data-target', l.target);
      edgesG.appendChild(line);
    });
  }

  function drawNodes() {
    nodesG.innerHTML = '';
    NODES.forEach(node => {
      const p = positions[node.id];
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('transform', `translate(${p.x},${p.y})`);
      g.setAttribute('data-id', node.id);
      g.style.cursor = 'grab';
      g.style.touchAction = 'none';

      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      circle.setAttribute('r', radius);
      circle.setAttribute('fill', '#ffffff');
      circle.setAttribute('stroke', '#7C3AED');
      circle.setAttribute('stroke-width', '2');
      circle.setAttribute('filter', 'url(#shadow)');

      const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      label.setAttribute('y', radius + 14);
      label.setAttribute('text-anchor', 'middle');
      label.setAttribute('fill', '#374151');
      label.setAttribute('font-size', '11');
      label.setAttribute('font-weight', '500');
      const title = node.title.length > 16 ? node.title.slice(0, 16) + '…' : node.title;
      label.textContent = title;
      const titleEl = document.createElementNS('http://www.w3.org/2000/svg', 'title');
      titleEl.textContent = node.title;
      g.appendChild(titleEl);

      g.appendChild(circle);
      g.appendChild(label);
      nodesG.appendChild(g);

      let dragging = false, ox = 0, oy = 0, moved = false;
      g.addEventListener('pointerdown', (e) => {
        dragging = true; moved = false; g.style.cursor = 'grabbing';
        g.setPointerCapture(e.pointerId);
        const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
        const ctm = viewport.getScreenCTM().inverse();
        const loc = pt.matrixTransform(ctm);
        ox = loc.x - p.x; oy = loc.y - p.y;
        e.stopPropagation();
      });
      g.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        moved = true;
        const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
        const ctm = viewport.getScreenCTM().inverse();
        const loc = pt.matrixTransform(ctm);
        p.x = loc.x - ox; p.y = loc.y - oy;
        g.setAttribute('transform', `translate(${p.x},${p.y})`);
        drawEdges();
      });
      g.addEventListener('pointerup', (e) => {
        if (dragging) { dragging = false; g.style.cursor = 'grab'; g.releasePointerCapture(e.pointerId); }
        if (!moved) {
          selectedId = node.id;
          nodesG.querySelectorAll('circle').forEach(c => { c.setAttribute('stroke-width', '2'); c.setAttribute('filter', 'url(#shadow)'); });
          circle.setAttribute('stroke-width', '4');
          circle.setAttribute('filter', 'url(#glow)');
          showDetail(node);
          highlightLinks(node.id);
        }
      });

      g.addEventListener('click', (e) => { e.stopPropagation(); });
    });
  }

  function highlightLinks(id) {
    edgesG.querySelectorAll('line').forEach(l => {
      const s = parseInt(l.getAttribute('data-source'));
      const t = parseInt(l.getAttribute('data-target'));
      if (s === id || t === id) {
        l.setAttribute('stroke', '#7C3AED'); l.setAttribute('stroke-width', '3');
      } else {
        l.setAttribute('stroke', '#c4b5fd'); l.setAttribute('stroke-width', '2');
      }
    });
  }

  function showDetail(node) {
    const panel = document.getElementById('detail-panel');
    document.getElementById('detail-title').textContent = node.title;
    document.getElementById('detail-content').textContent = node.content || '';
    const links = LINKS.filter(l => l.source === node.id || l.target === node.id);
    const linkTitles = links.map(l => {
      const other = NODES.find(n => n.id === (l.source === node.id ? l.target : l.source));
      return other ? other.title : '';
    }).filter(Boolean);
    document.getElementById('detail-links').innerHTML = linkTitles.length
      ? '<strong>Linked:</strong> ' + linkTitles.join(', ')
      : '<span class="muted">No links</span>';
    const editUrl = panel.dataset.editUrl || '/nodes/update/';
    const linkUrl = panel.dataset.linkUrl || '/nodes/link/';
    const deleteUrl = panel.dataset.deleteUrl || '/nodes/delete/';
    document.getElementById('detail-edit').href = editUrl + node.id + '/';
    document.getElementById('detail-link').href = linkUrl + node.id + '/';
    document.getElementById('detail-delete').href = deleteUrl + node.id + '/';
    panel.style.display = 'block';
  }

  // pan + pinch zoom
  let panning = false, px = 0, py = 0;
  const pointers = new Map();
  let lastPinchDist = null;

  svg.addEventListener('pointerdown', (e) => {
    if (e.target === svg || e.target.id === 'viewport' || e.target.tagName === 'svg' || e.target.tagName === 'g') {
      // only pan if clicking empty space
    }
  });

  wrapper.addEventListener('pointerdown', (e) => {
    if (e.target === svg || e.target.id === 'viewport') {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 1) {
        panning = true; svg.style.cursor = 'grabbing';
        px = e.clientX - tx; py = e.clientY - ty;
      }
    }
  });
  wrapper.addEventListener('pointermove', (e) => {
    if (pointers.has(e.pointerId)) {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    }
    if (pointers.size === 2) {
      const pts = Array.from(pointers.values());
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      if (lastPinchDist) {
        const factor = dist / lastPinchDist;
        const rect = wrapper.getBoundingClientRect();
        const cx = (pts[0].x + pts[1].x) / 2 - rect.left;
        const cy = (pts[0].y + pts[1].y) / 2 - rect.top;
        const newScale = Math.min(Math.max(0.4, scale * factor), 3);
        const f = newScale / scale;
        tx = cx - (cx - tx) * f;
        ty = cy - (cy - ty) * f;
        scale = newScale;
        transform();
      }
      lastPinchDist = dist;
      panning = false;
      return;
    }
    if (panning) {
      tx = e.clientX - px; ty = e.clientY - py;
      transform();
    }
  });
  wrapper.addEventListener('pointerup', (e) => {
    pointers.delete(e.pointerId);
    if (pointers.size < 2) lastPinchDist = null;
    if (panning && pointers.size === 0) { panning = false; svg.style.cursor = 'grab'; }
  });
  wrapper.addEventListener('pointercancel', (e) => { pointers.delete(e.pointerId); lastPinchDist = null; });

  svg.addEventListener('wheel', (e) => {
    e.preventDefault();
    const rect = wrapper.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const delta = e.deltaY > 0 ? 0.9 : 1.1;
    const newScale = Math.min(Math.max(0.4, scale * delta), 3);
    const factor = newScale / scale;
    tx = mx - (mx - tx) * factor;
    ty = my - (my - ty) * factor;
    scale = newScale;
    transform();
    const sl=document.getElementById('zoomSlider'); if(sl) sl.value=scale;
  });

  // reset button
  const resetBtn = document.createElement('button');
  resetBtn.textContent = 'Reset View';
  resetBtn.style.cssText = 'position:absolute; top:8px; right:8px; padding:4px 8px; font-size:12px; border:1px solid #7C3AED; background:#fff; color:#7C3AED; border-radius:6px; cursor:pointer; z-index:5;';
  wrapper.appendChild(resetBtn);
  resetBtn.addEventListener('click', () => { scale = 1; centerView(); });

  // dot grid background on wrapper
  wrapper.style.background = 'radial-gradient(circle, #e5e7eb 1px, transparent 1px)';
  wrapper.style.backgroundSize = '20px 20px';

  // wire slider
  const slider = document.getElementById('zoomSlider');
  if (slider) slider.addEventListener('input', function(){ window.setScale(parseFloat(this.value)); });
  const zi = document.getElementById('zoom-in'); if (zi) zi.addEventListener('click', function(){ const s=document.getElementById('zoomSlider'); s.value=Math.min(3,parseFloat(s.value)+0.1); window.setScale(parseFloat(s.value)); });
  const zo = document.getElementById('zoom-out'); if (zo) zo.addEventListener('click', function(){ const s=document.getElementById('zoomSlider'); s.value=Math.max(0.4,parseFloat(s.value)-0.1); window.setScale(parseFloat(s.value)); });

  window.zoomIn = function(){ const s=document.getElementById('zoomSlider'); if(s){ s.value=Math.min(3,parseFloat(s.value)+0.1); window.setScale(parseFloat(s.value)); } };
  window.zoomOut = function(){ const s=document.getElementById('zoomSlider'); if(s){ s.value=Math.max(0.4,parseFloat(s.value)-0.1); window.setScale(parseFloat(s.value)); } };
  window.setZoom = function(v){ window.setScale(parseFloat(v)); };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initMap); else initMap();

