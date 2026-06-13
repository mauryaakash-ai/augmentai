/**
 * dashboard.js — AugmentAI Dashboard Logic
 * Handles upload, 56-preset selector, all augmentation controls,
 * live preview, batch generation, stats, history.
 * © 2026 AugmentAI
 */

// ── State ─────────────────────────────────────────────────────────
let currentFilename = null;
let currentFileInfo = null;
let allPresets      = {};   // loaded from /presets API

// ── Preset augmentation key lists (all 56 presets → visible toggles) ─
// Maps each preset id to the augmentation keys it enables in the sidebar
const PRESET_TOGGLES = {
  basic_resize             : ['resize'],
  basic_crop               : ['random_crop'],
  normalization            : ['brightness','contrast'],
  geometric_standard       : ['horizontal_flip','rotation','translation','scaling'],
  geometric_heavy          : ['horizontal_flip','vertical_flip','rotation','shearing','perspective'],
  color_standard           : ['brightness','contrast','saturation'],
  color_jitter             : ['brightness','contrast','saturation','hue_shift'],
  noise_light              : ['gaussian_noise'],
  noise_heavy              : ['gaussian_noise','salt_pepper'],
  blur_set                 : ['gaussian_blur','motion_blur'],
  weather_rain             : ['rain','brightness'],
  weather_fog              : ['fog','contrast'],
  weather_snow             : ['snow','brightness'],
  weather_mixed            : ['rain','fog','brightness'],
  occlusion_cutout         : ['cutout'],
  occlusion_erasing        : ['random_erasing'],
  occlusion_grid           : ['cutout'],
  classification           : ['horizontal_flip','rotation','brightness','contrast','random_crop'],
  classification_advanced  : ['horizontal_flip','rotation','brightness','contrast','random_crop','cutout','gaussian_noise'],
  object_detection         : ['horizontal_flip','scaling','translation','brightness','gaussian_noise'],
  yolo_detection           : ['horizontal_flip','scaling','rotation','brightness','saturation','hue_shift'],
  semantic_segmentation    : ['random_crop','rotation','horizontal_flip','elastic','scaling','brightness'],
  instance_segmentation    : ['random_crop','horizontal_flip','rotation','perspective','brightness'],
  ocr_general              : ['rotation','brightness','contrast','gaussian_noise','perspective'],
  document_scan            : ['shearing','perspective','contrast','brightness','gaussian_noise'],
  invoice_processing       : ['rotation','perspective','brightness','contrast','sharpen'],
  handwritten_text         : ['rotation','elastic','brightness','contrast'],
  number_plate_detection   : ['perspective','rotation','motion_blur','gaussian_noise','brightness','contrast'],
  number_plate_ocr         : ['rotation','brightness','contrast','motion_blur','gaussian_noise','perspective'],
  face_recognition         : ['horizontal_flip','rotation','brightness','contrast','gaussian_noise','auto_crop'],
  face_detection           : ['horizontal_flip','rotation','scaling','brightness'],
  pose_estimation          : ['rotation','scaling','horizontal_flip','brightness'],
  keypoint_detection       : ['rotation','translation','scaling'],
  medical_imaging          : ['rotation','clahe','gaussian_blur','elastic','brightness'],
  xray_ct                  : ['rotation','clahe','elastic','brightness','contrast'],
  mri_analysis             : ['rotation','elastic','gaussian_noise','brightness'],
  skin_lesion              : ['rotation','horizontal_flip','vertical_flip','elastic','clahe','brightness'],
  retinal                  : ['horizontal_flip','rotation','clahe','elastic','gaussian_blur'],
  satellite                : ['rotation','vertical_flip','horizontal_flip','scaling','clahe'],
  drone_vision             : ['rotation','fog','motion_blur','brightness'],
  land_cover               : ['rotation','horizontal_flip','vertical_flip','brightness','saturation'],
  autonomous_driving       : ['rain','fog','motion_blur','sun_flare','shadow','brightness'],
  traffic_sign             : ['rotation','perspective','gaussian_noise','brightness','contrast'],
  lane_detection           : ['rotation','perspective','brightness','shadow'],
  defect_detection         : ['rotation','gaussian_noise','brightness','contrast','sharpen'],
  quality_control          : ['rotation','brightness','contrast','clahe'],
  self_supervised          : ['random_crop','horizontal_flip','brightness','contrast','saturation','gaussian_blur','hue_shift'],
  contrastive_learning     : ['random_crop','horizontal_flip','brightness','contrast','gaussian_blur','grayscale'],
  gan_training             : ['random_crop','horizontal_flip','scaling','brightness','gaussian_noise'],
  image_restoration        : ['gaussian_blur','gaussian_noise','brightness','contrast'],
  video_analysis           : ['motion_blur','brightness','contrast'],
  object_tracking          : ['motion_blur','scaling','brightness'],
  action_recognition       : ['random_crop','horizontal_flip','motion_blur'],
  low_light                : ['clahe','brightness','contrast','gaussian_noise'],
  synthetic_data           : ['rotation','perspective','brightness','cutout'],
  hyperspectral            : ['gaussian_noise','brightness','contrast'],
};

// ── Init ──────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  loadPresetsFromServer();   // populate dropdown dynamically
  bindFileInputs();
  bindZipUpload();
  bindDropZones();
  bindAugToggles();
  bindPresetSelect();
  bindButtons();
  loadStats();
  loadHistory();

  // URL ?preset= param
  const params = new URLSearchParams(window.location.search);
  const preset = params.get('preset');
  if (preset) {
    // Wait for presets to load then apply
    setTimeout(() => {
      const sel = document.getElementById('presetSelect');
      if (sel) { sel.value = preset; applyPreset(preset); }
    }, 600);
  }

  // Restore file from home page upload
  const lastUpload = sessionStorage.getItem('lastUpload');
  if (lastUpload) {
    try {
      const uploads = JSON.parse(lastUpload);
      if (uploads.length) setCurrentFile(uploads[0]);
    } catch (_) {}
  }
});

// ── Load all 56 presets from server and build grouped dropdown ────
function loadPresetsFromServer() {
  fetch('/presets')
    .then(r => r.json())
    .then(catalog => {
      const sel = document.getElementById('presetSelect');
      if (!sel) return;

      // Keep first blank option
      sel.innerHTML = '<option value="">— Custom (manual) —</option>';

      Object.entries(catalog).forEach(([category, presets]) => {
        const grp = document.createElement('optgroup');
        grp.label = category;
        presets.forEach(p => {
          const opt = document.createElement('option');
          opt.value = p.id;
          opt.textContent = p.name;
          grp.appendChild(opt);
        });
        sel.appendChild(grp);
      });

      // Re-apply URL preset after dropdown is populated
      const params = new URLSearchParams(window.location.search);
      const preset = params.get('preset');
      if (preset) { sel.value = preset; applyPreset(preset); }
    })
    .catch(() => {});
}

// ── Upload tab switcher ───────────────────────────────────────────
function switchUploadTab(tab) {
  document.getElementById('tabImg').classList.toggle('active', tab === 'img');
  document.getElementById('tabZip').classList.toggle('active', tab === 'zip');
  document.getElementById('panelImg').classList.toggle('d-none', tab !== 'img');
  document.getElementById('panelZip').classList.toggle('d-none', tab !== 'zip');
}

// ── File input binding ────────────────────────────────────────────
function bindFileInputs() {
  ['sidebarFileInput', 'mainFileInput'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', e => handleImageUpload(e.target.files[0]));
  });
}

function bindZipUpload() {
  const el = document.getElementById('zipFileInput');
  if (el) el.addEventListener('change', e => handleZipUpload(e.target.files[0]));
}

function bindDropZones() {
  bindDrop('sidebarDropZone', (files) => handleImageUpload(files[0]));
  bindDrop('zipDropZone',     (files) => handleZipUpload(files[0]));
}

function bindDrop(id, handler) {
  const zone = document.getElementById(id);
  if (!zone) return;
  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-over'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
  zone.addEventListener('drop', e => {
    e.preventDefault(); zone.classList.remove('drag-over');
    handler(e.dataTransfer.files);
  });
}

function handleImageUpload(file) {
  if (!file) return;
  const fd = new FormData();
  fd.append('files', file);
  showToast('Uploading image…', 'info');
  fetch('/upload', { method: 'POST', body: fd })
    .then(r => r.json())
    .then(data => {
      if (data.error) { showToast(data.error, 'danger'); return; }
      setCurrentFile(data.uploaded[0]);
      showToast('Image uploaded ✓', 'success');
    })
    .catch(() => showToast('Upload failed', 'danger'));
}

function handleZipUpload(file) {
  if (!file) return;
  if (!file.name.toLowerCase().endsWith('.zip')) {
    showToast('Please select a .zip file', 'warning'); return;
  }

  const fd = new FormData();
  fd.append('files', file);
  const infoEl  = document.getElementById('zipInfo');
  const strip   = document.getElementById('uploadedStrip');

  // Show animated progress bar
  if (infoEl) {
    infoEl.classList.remove('d-none');
    infoEl.innerHTML = `
      <div class="d-flex align-items-center gap-2 mb-1">
        <div class="spinner-border spinner-border-sm text-info" role="status"></div>
        <span>Extracting <strong>${file.name}</strong> (${(file.size/1024/1024).toFixed(1)} MB)…</span>
      </div>
      <div class="progress" style="height:5px">
        <div id="zipProgressBar" class="progress-bar progress-bar-striped progress-bar-animated bg-info" style="width:0%"></div>
      </div>
      <div id="zipProgressText" class="text-muted mt-1" style="font-size:.72rem">Uploading…</div>`;
  }

  // Animate progress bar during upload using XHR so we get upload progress events
  const xhr = new XMLHttpRequest();

  xhr.upload.addEventListener('progress', (e) => {
    if (e.lengthComputable) {
      const pct = Math.round((e.loaded / e.total) * 60); // 0-60% = uploading phase
      const bar = document.getElementById('zipProgressBar');
      const txt = document.getElementById('zipProgressText');
      if (bar) bar.style.width = pct + '%';
      if (txt) txt.textContent = 'Uploading ' + pct + '% (' + (e.loaded/1024/1024).toFixed(1) + ' / ' + (e.total/1024/1024).toFixed(1) + ' MB)';
    }
  });

  xhr.addEventListener('load', () => {
    const bar = document.getElementById('zipProgressBar');
    const txt = document.getElementById('zipProgressText');

    // Animate 60→100% during server extraction
    let pct = 60;
    const ticker = setInterval(() => {
      pct = Math.min(pct + 5, 95);
      if (bar) bar.style.width = pct + '%';
      if (txt) txt.textContent = 'Extracting images… ' + pct + '%';
    }, 120);

    try {
      const data = JSON.parse(xhr.responseText);
      clearInterval(ticker);

      if (data.error) {
        showToast(data.error, 'danger');
        if (infoEl) infoEl.innerHTML = '<span class="text-danger">' + data.error + '</span>';
        return;
      }

      const count = data.uploaded.length;
      if (bar) { bar.style.width = '100%'; bar.classList.remove('progress-bar-animated', 'bg-info'); bar.classList.add('bg-success'); }
      if (txt) txt.textContent = 'Done! ' + count + ' images extracted in ' + ((Date.now() - startTime) / 1000).toFixed(1) + 's';
      showToast('ZIP extracted: ' + count + ' images ready', 'success');

      // Show thumbnail strip
      if (strip && data.uploaded.length) {
        strip.classList.remove('d-none');
        strip.innerHTML = '';
        data.uploaded.slice(0, 20).forEach(f => {   // show max 20 thumbs
          const img = document.createElement('img');
          img.src = f.url; img.title = f.original_name;
          img.className = 'gallery-thumb';
          img.style.cursor = 'pointer';
          img.addEventListener('click', () => setCurrentFile(f));
          strip.appendChild(img);
        });
        if (data.uploaded.length > 20) {
          const more = document.createElement('div');
          more.className = 'gallery-thumb d-flex align-items-center justify-content-center bg-primary-subtle text-primary rounded fw-bold small';
          more.textContent = '+' + (data.uploaded.length - 20) + ' more';
          strip.appendChild(more);
        }
      }

      // Auto-select first image
      if (data.uploaded.length) setCurrentFile(data.uploaded[0]);

    } catch (e) {
      clearInterval(ticker);
      showToast('ZIP processing failed', 'danger');
    }
  });

  xhr.addEventListener('error', () => {
    showToast('ZIP upload failed — network error', 'danger');
    if (infoEl) infoEl.innerHTML = '<span class="text-danger">Upload failed</span>';
  });

  const startTime = Date.now();
  xhr.open('POST', '/upload');
  xhr.send(fd);
}

function setCurrentFile(fileInfo) {
  currentFilename = fileInfo.saved_name;
  currentFileInfo = fileInfo;

  const img = document.getElementById('originalImg');
  const ph  = document.getElementById('originalPlaceholder');
  if (img && ph) {
    img.src = fileInfo.url;
    img.classList.remove('d-none');
    ph.classList.add('d-none');
  }

  // Badge
  const badge = document.getElementById('currentFileBadge');
  const label = document.getElementById('currentFileLabel');
  if (badge && label) {
    badge.classList.remove('d-none');
    label.textContent = fileInfo.original_name;
  }

  showMetadata(fileInfo);
  const s = document.getElementById('statUploaded');
  if (s) s.textContent = parseInt(s.textContent || 0) + 1;
}

function showMetadata(info) {
  const card = document.getElementById('metadataCard');
  const content = document.getElementById('metadataContent');
  if (!card || !content) return;
  card.classList.remove('d-none');
  content.innerHTML = `
    <div class="col-6 col-md-3"><span class="text-secondary">Filename</span><br>
      <strong class="text-truncate d-block" style="max-width:140px">${info.original_name}</strong></div>
    <div class="col-6 col-md-3"><span class="text-secondary">Dimensions</span><br>
      <strong>${info.width} × ${info.height}</strong></div>
    <div class="col-6 col-md-3"><span class="text-secondary">Format</span><br>
      <strong>${info.format}</strong></div>
    <div class="col-6 col-md-3"><span class="text-secondary">Size</span><br>
      <strong>${formatBytes(info.size_bytes)}</strong></div>`;
}

// ── Augmentation toggle binding ───────────────────────────────────
function bindAugToggles() {
  document.querySelectorAll('.aug-chk').forEach(chk => {
    chk.addEventListener('change', () => {
      const key = chk.id.replace('chk_', '');
      const params = document.getElementById('params_' + key);
      if (params) params.classList.toggle('visible', chk.checked);
      updateActiveCount();
    });
  });
}

function updateActiveCount() {
  const count = document.querySelectorAll('.aug-chk:checked').length;
  const el = document.getElementById('activeAugCount');
  if (el) el.textContent = count + ' active';
  const statAugs = document.getElementById('statAugs');
  if (statAugs) statAugs.textContent = count;
}

// ── Collect current augmentation settings from sidebar sliders ────
function collectAugmentations() {
  const result = {};
  document.querySelectorAll('.aug-chk').forEach(chk => {
    if (!chk.checked) return;
    const key = chk.id.replace('chk_', '');
    result[key] = {};
    const paramBlock = document.getElementById('params_' + key);
    if (!paramBlock) return;
    paramBlock.querySelectorAll('[data-param][data-key]').forEach(input => {
      result[key][input.dataset.key] = parseFloat(input.value) || input.value;
    });
    if (key === 'resize') {
      const w = document.getElementById('resize_w');
      const h = document.getElementById('resize_h');
      if (w && h) { result[key].width = parseInt(w.value); result[key].height = parseInt(h.value); }
    }
  });
  return result;
}

// ── Preset select binding ─────────────────────────────────────────
function bindPresetSelect() {
  const sel = document.getElementById('presetSelect');
  if (!sel) return;
  sel.addEventListener('change', () => {
    if (sel.value) applyPreset(sel.value);
    else clearAllToggles();
  });
}

function applyPreset(preset) {
  clearAllToggles();
  const keys = PRESET_TOGGLES[preset] || [];
  keys.forEach(key => {
    const chk = document.getElementById('chk_' + key);
    if (chk) { chk.checked = true; chk.dispatchEvent(new Event('change')); }
  });
  updateActiveCount();
  const sel = document.getElementById('presetSelect');
  const name = sel ? (sel.options[sel.selectedIndex]?.text || preset) : preset;
  showToast('Preset "' + name + '" applied (' + keys.length + ' augmentations)', 'success');
}

function clearAllToggles() {
  document.querySelectorAll('.aug-chk').forEach(chk => {
    chk.checked = false;
    const key = chk.id.replace('chk_', '');
    const params = document.getElementById('params_' + key);
    if (params) params.classList.remove('visible');
  });
  updateActiveCount();
}

// ── Live Preview ──────────────────────────────────────────────────
function bindButtons() {
  const previewBtn  = document.getElementById('previewBtn');
  const generateBtn = document.getElementById('generateBtn');
  if (previewBtn)  previewBtn.addEventListener('click', doPreview);
  if (generateBtn) generateBtn.addEventListener('click', doGenerate);
}

function doPreview() {
  if (!currentFilename) { showToast('Please upload an image first', 'warning'); return; }
  const augs = collectAugmentations();
  const preset = document.getElementById('presetSelect')?.value || null;
  if (!Object.keys(augs).length && !preset) {
    showToast('Enable at least one augmentation or choose a preset', 'warning'); return;
  }

  const spinner = document.getElementById('previewSpinner');
  const ph      = document.getElementById('augmentedPlaceholder');
  const img     = document.getElementById('augmentedImg');
  if (spinner) spinner.classList.remove('d-none');
  if (ph) ph.classList.add('d-none');
  if (img) img.classList.add('d-none');

  fetch('/preview', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename: currentFilename, augmentations: augs }),
  })
    .then(r => r.json())
    .then(data => {
      if (spinner) spinner.classList.add('d-none');
      if (data.error) { showToast(data.error, 'danger'); return; }
      if (img) { img.src = data.preview; img.classList.remove('d-none'); }
    })
    .catch(() => { if (spinner) spinner.classList.add('d-none'); showToast('Preview failed', 'danger'); });
}

// ── Generate Dataset ──────────────────────────────────────────────
function doGenerate() {
  if (!currentFilename) { showToast('Please upload an image first', 'warning'); return; }
  const augs   = collectAugmentations();
  const preset = document.getElementById('presetSelect')?.value || null;
  if (!Object.keys(augs).length && !preset) {
    showToast('Enable at least one augmentation or choose a preset', 'warning'); return;
  }

  const numCopies   = parseInt(document.getElementById('numCopies')?.value || 5);
  const progressEl  = document.getElementById('genProgress');
  const progressBar = document.getElementById('genProgressBar');
  const progressTxt = document.getElementById('genProgressText');
  const generateBtn = document.getElementById('generateBtn');

  if (progressEl)  progressEl.classList.remove('d-none');
  if (generateBtn) generateBtn.disabled = true;

  let pct = 5;
  const ticker = setInterval(() => {
    pct = Math.min(pct + 4, 88);
    if (progressBar) progressBar.style.width = pct + '%';
    if (progressTxt) progressTxt.textContent = 'Processing… ' + pct + '%';
  }, 180);

  fetch('/augment', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filename: currentFilename,
      augmentations: augs,
      num_copies: numCopies,
      preset: preset || null,
    }),
  })
    .then(r => r.json())
    .then(data => {
      clearInterval(ticker);
      if (progressBar) progressBar.style.width = '100%';
      if (progressTxt) progressTxt.textContent = 'Done! ✓';
      if (generateBtn) generateBtn.disabled = false;
      if (data.error) { showToast(data.error, 'danger'); return; }

      updateStat('statGenerated', data.num_generated);
      const timeEl = document.getElementById('statTime');
      if (timeEl) timeEl.textContent = formatTime(data.processing_time);
      showToast('Generated ' + data.num_generated + ' images in ' + formatTime(data.processing_time), 'success');
      loadHistory();
      setTimeout(() => { window.location.href = '/results?session_id=' + data.session_id; }, 1000);
    })
    .catch(() => {
      clearInterval(ticker);
      if (generateBtn) generateBtn.disabled = false;
      showToast('Generation failed', 'danger');
    });
}

function updateStat(id, delta) {
  const el = document.getElementById(id);
  if (el) el.textContent = parseInt(el.textContent || 0) + delta;
}

// ── Load stats ────────────────────────────────────────────────────
function loadStats() {
  fetch('/stats')
    .then(r => r.json())
    .then(data => {
      const u = document.getElementById('statUploaded');
      const g = document.getElementById('statGenerated');
      if (u) u.textContent = data.total_originals_uploaded;
      if (g) g.textContent = data.total_images_generated;
    })
    .catch(() => {});
}

// ── Load history ──────────────────────────────────────────────────
function loadHistory() {
  fetch('/history')
    .then(r => r.json())
    .then(rows => {
      const tbody = document.getElementById('historyBody');
      if (!tbody) return;
      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted py-4">No history yet</td></tr>';
        return;
      }
      tbody.innerHTML = rows.map(r => `
        <tr>
          <td class="text-truncate" style="max-width:110px" title="${r.original_filename}">${r.original_filename}</td>
          <td>${r.preset_name
            ? '<span class="badge bg-indigo-subtle text-primary">' + r.preset_name.replace(/_/g,' ') + '</span>'
            : r.augmentations_applied.slice(0,2).map(a =>
                '<span class="badge bg-primary-subtle text-primary me-1">' + a.replace(/_/g,' ') + '</span>'
              ).join('') + (r.augmentations_applied.length > 2 ? '<span class="badge bg-secondary-subtle text-secondary">+' + (r.augmentations_applied.length-2) + '</span>' : '')}
          </td>
          <td>${r.num_copies}</td>
          <td>${r.num_files}</td>
          <td>${formatTime(r.processing_time)}</td>
          <td>${new Date(r.created_at).toLocaleDateString()}</td>
          <td>
            <a href="/results?session_id=${r.session_id}" class="btn btn-sm btn-outline-primary py-0 px-2 me-1">
              <i class="bi bi-eye"></i>
            </a>
            <a href="/download-zip?session_id=${r.session_id}" class="btn btn-sm btn-outline-secondary py-0 px-2">
              <i class="bi bi-download"></i>
            </a>
          </td>
        </tr>`).join('');
    })
    .catch(() => {});
}
