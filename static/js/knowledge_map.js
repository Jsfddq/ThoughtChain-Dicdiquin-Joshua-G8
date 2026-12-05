const nodesDataEl = document.getElementById('nodes-data');
const linksDataEl = document.getElementById('links-data');
if (nodesDataEl && linksDataEl) {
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
    const angle = (i / n) * 2 * Math.PI;
    const r = Math.max(120, n * 30);
    positions[node.id] = { x: 400 + r * Math.cos(angle), y: 180 + r * Math.sin(angle) };
  });

  let selectedId = null;

  function transform() {
    viewport.setAttribute('transform', `translate(${tx},${ty}) scale(${scale})`);
  }

  function centerView() {
    if (NODES.length === 0) return;
    const xs = NODES.map(nd => positions[nd.id].x);
    const ys = NODES.map(nd => positions[nd.id].y);
    const minX = Math.min(...xs), maxX = Math.max(...xs);
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    const cx = (minX + maxX) / 2;
    const cy = (minY + maxY) / 2;
    const w = wrapper.clientWidth || 800;
    const h = wrapper.clientHeight || 400;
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

      // pointer drag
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
          // tap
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
    document.getElementById('detail-edit').href = '/nodes/update/' + node.id + '/';
    document.getElementById('detail-link').href = '/nodes/link/' + node.id + '/';
    document.getElementById('detail-delete').href = '/nodes/delete/' + node.id + '/';
    panel.style.display = 'block';
  }

  // pan + pinch zoom
  let panning = false, px = 0, py = 0;
  const pointers = new Map();
  let lastPinchDist = null;

  svg.addEventListener('pointerdown', (e) => {
    if (e.target === svg || e.target.id === 'viewport' || e.target.tagName === 'svg') {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 1) {
        panning = true; svg.style.cursor = 'grabbing';
        px = e.clientX - tx; py = e.clientY - ty;
      }
    }
  });
  svg.addEventListener('pointermove', (e) => {
    if (pointers.has(e.pointerId)) {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    }
    if (pointers.size === 2) {
      // pinch
      const pts = Array.from(pointers.values());
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      if (lastPinchDist) {
        const factor = dist / lastPinchDist;
        scale = Math.min(Math.max(0.4, scale * factor), 3);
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
  svg.addEventListener('pointerup', (e) => {
    pointers.delete(e.pointerId);
    if (pointers.size < 2) lastPinchDist = null;
    if (panning && pointers.size === 0) { panning = false; svg.style.cursor = 'grab'; }
  });
  svg.addEventListener('pointercancel', (e) => { pointers.delete(e.pointerId); lastPinchDist = null; });

  svg.addEventListener('wheel', (e) => {
    e.preventDefault();
    const delta = e.deltaY > 0 ? 0.9 : 1.1;
    scale = Math.min(Math.max(0.4, scale * delta), 3);
    transform();
  });

  // reset button
  const resetBtn = document.createElement('button');
  resetBtn.textContent = 'Reset View';
  resetBtn.style.cssText = 'position:absolute; top:8px; right:8px; padding:4px 8px; font-size:12px; border:1px solid #7C3AED; background:#fff; color:#7C3AED; border-radius:6px; cursor:pointer; z-index:5;';
  wrapper.appendChild(resetBtn);
  resetBtn.addEventListener('click', () => { scale = 1; centerView(); });

  drawEdges();
  drawNodes();
  centerView();
}
