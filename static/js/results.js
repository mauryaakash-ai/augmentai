/**
 * results.js – logic for the results gallery page
 */

let allFiles = [];
let sessionData = null;

document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  const sessionId = params.get('session_id') || '';

  if (sessionId) {
    loadSession(sessionId);
  } else {
    document.getElementById('resultsSubtitle').textContent = 'No session selected.';
    document.getElementById('resultsGrid').innerHTML =
      '<p class="text-muted text-center w-100 py-5">No session selected. Go to the Dashboard to generate images.</p>';
  }

  // Search filter
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    searchInput.addEventListener('input', () => filterGrid(searchInput.value));
  }

  // Thumbnail size slider
  const thumbSlider = document.getElementById('thumbSize');
  if (thumbSlider) {
    thumbSlider.addEventListener('input', () => {
      const size = thumbSlider.value;
      document.getElementById('resultsGrid').style.gridTemplateColumns =
        `repeat(auto-fill, minmax(${size}px, 1fr))`;
      document.querySelectorAll('.result-thumb').forEach(img => {
        img.style.height = `${Math.round(size * 0.75)}px`;
      });
    });
  }
});

// ── Load session data ─────────────────────────────────────────────
function loadSession(sessionId) {
  fetch(`/session/${sessionId}`)
    .then(r => r.json())
    .then(data => {
      if (data.error) {
        document.getElementById('resultsSubtitle').textContent = 'Session not found.';
        return;
      }
      sessionData = data;
      allFiles = data.output_files;
      renderStats(data);
      renderAugTags(data.augmentations_applied);
      renderDownloadButtons(sessionId);
      renderGrid(allFiles);
    })
    .catch(() => {
      document.getElementById('resultsSubtitle').textContent = 'Failed to load session.';
    });
}

// ── Stats ─────────────────────────────────────────────────────────
function renderStats(data) {
  const subtitle = document.getElementById('resultsSubtitle');
  if (subtitle) subtitle.textContent =
    `Session ${data.session_id.slice(0, 8)} · Generated ${data.num_copies} images`;

  setText('rsTotal', data.num_copies);
  setText('rsAugs', data.augmentations_applied.length);
  setText('rsTime', formatTime(data.processing_time));
  setText('rsSource', truncate(data.original_filename, 16));
}

function setText(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}

function truncate(str, n) {
  return str.length <= n ? str : str.slice(0, n) + '…';
}

// ── Aug tags ──────────────────────────────────────────────────────
function renderAugTags(augs) {
  const container = document.getElementById('augTags');
  if (!container) return;
  if (!augs.length) { container.innerHTML = '<span class="text-muted small">None recorded</span>'; return; }

  const colors = ['primary','success','warning','danger','info','secondary'];
  container.innerHTML = augs.map((a, i) =>
    `<span class="badge rounded-pill bg-${colors[i % colors.length]}-subtle text-${colors[i % colors.length]} px-3 py-2">
      ${a.replace(/_/g, ' ')}
    </span>`
  ).join('');
}

// ── Download buttons ──────────────────────────────────────────────
function renderDownloadButtons(sessionId) {
  const container = document.getElementById('downloadButtons');
  if (!container) return;
  container.innerHTML = `
    <a href="/download-zip?session_id=${sessionId}" class="btn btn-primary">
      <i class="bi bi-file-earmark-zip me-2"></i>Download ZIP
    </a>
    <a href="/download-report?session_id=${sessionId}" class="btn btn-outline-secondary">
      <i class="bi bi-file-earmark-text me-2"></i>Download Report
    </a>`;
}

// ── Grid ──────────────────────────────────────────────────────────
function renderGrid(files) {
  const grid = document.getElementById('resultsGrid');
  if (!grid) return;

  if (!files.length) {
    grid.innerHTML = '<p class="text-muted text-center w-100 py-5">No images found.</p>';
    return;
  }

  grid.innerHTML = files.map(fname => `
    <div class="result-card card border-0 shadow-sm" onclick="openLightbox('${fname}')">
      <div style="overflow:hidden">
        <img
          src="/static/uploads/augmented/${fname}"
          class="result-thumb"
          alt="${fname}"
          loading="lazy"
        />
      </div>
      <div class="card-body p-2">
        <p class="small fw-semibold mb-0 text-truncate">${fname}</p>
        <div class="d-flex justify-content-end mt-1">
          <a href="/download/${fname}"
             class="btn btn-xs btn-outline-primary btn-sm py-0 px-2"
             onclick="event.stopPropagation()">
            <i class="bi bi-download"></i>
          </a>
        </div>
      </div>
    </div>`).join('');
}

// ── Filter ────────────────────────────────────────────────────────
function filterGrid(query) {
  const filtered = query
    ? allFiles.filter(f => f.toLowerCase().includes(query.toLowerCase()))
    : allFiles;
  renderGrid(filtered);
}

// ── Lightbox ──────────────────────────────────────────────────────
function openLightbox(fname) {
  const img  = document.getElementById('lightboxImg');
  const dl   = document.getElementById('lightboxDownload');
  const title = document.getElementById('lightboxTitle');

  if (img) img.src = `/static/uploads/augmented/${fname}`;
  if (dl)  dl.href = `/download/${fname}`;
  if (title) title.textContent = fname;

  const modal = new bootstrap.Modal(document.getElementById('lightboxModal'));
  modal.show();
}
