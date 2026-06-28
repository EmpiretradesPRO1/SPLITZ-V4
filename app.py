import os
import uuid
import random
import subprocess
import math
import base64
from flask import Flask, request, jsonify, send_file, Response
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
UPLOAD_FOLDER = '/tmp/splitz_uploads'
OUTPUT_FOLDER = '/tmp/splitz_outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

LOGO_PATH = os.path.join(os.path.dirname(__file__), 'logo.png')
LOGO_B64 = ""
if os.path.exists(LOGO_PATH):
    with open(LOGO_PATH, 'rb') as f:
        LOGO_B64 = base64.b64encode(f.read()).decode()

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0">
<title>Splitz by Empire</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }

:root {
  --p: #8b5cf6;
  --c: #06b6d4;
  --p2: #7c3aed;
  --c2: #0891b2;
  --bg: #050508;
  --bg2: #0d0d14;
  --bg3: #12121c;
  --border: rgba(139,92,246,0.15);
  --text: #f1f5f9;
  --muted: #64748b;
}

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', -apple-system, sans-serif;
  min-height: 100vh;
  overflow-x: hidden;
}

/* Ambient background glow */
body::before {
  content: '';
  position: fixed;
  top: -30%;
  left: -20%;
  width: 70%;
  height: 70%;
  background: radial-gradient(ellipse, rgba(139,92,246,0.12) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}
body::after {
  content: '';
  position: fixed;
  bottom: -20%;
  right: -20%;
  width: 60%;
  height: 60%;
  background: radial-gradient(ellipse, rgba(6,182,212,0.10) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}

.wrap {
  position: relative;
  z-index: 1;
  max-width: 480px;
  margin: 0 auto;
  padding: 0 0 100px;
}

/* Header */
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 20px 16px;
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(20px);
  background: rgba(5,5,8,0.7);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo-img { height: 36px; width: auto; }

.badge {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  background: linear-gradient(135deg, var(--p), var(--c));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* Hero section */
.hero {
  padding: 32px 20px 24px;
  text-align: center;
}

.hero-title {
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 10px;
}

.hero-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 12px;
  color: var(--muted);
}

.hero-steps .step {
  display: flex;
  align-items: center;
  gap: 5px;
  font-weight: 500;
}

.hero-steps .dot {
  width: 5px; height: 5px;
  border-radius: 50%;
  background: var(--border);
}

.step-icon {
  width: 24px; height: 24px;
  border-radius: 6px;
  background: linear-gradient(135deg, rgba(139,92,246,0.2), rgba(6,182,212,0.2));
  display: flex; align-items: center; justify-content: center;
  font-size: 12px;
}

/* Cards */
.card {
  margin: 0 16px 12px;
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 20px;
  position: relative;
  overflow: hidden;
  transition: border-color 0.3s;
}

.card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(139,92,246,0.4), transparent);
}

.card:hover { border-color: rgba(139,92,246,0.3); }

.card-eyebrow {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.card-eyebrow::before {
  content: '';
  width: 3px; height: 3px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--p), var(--c));
}

/* Upload zone */
.upload-zone {
  border: 1.5px dashed rgba(139,92,246,0.25);
  border-radius: 16px;
  padding: 32px 16px;
  text-align: center;
  cursor: pointer;
  position: relative;
  transition: all 0.3s;
  background: rgba(139,92,246,0.03);
}

.upload-zone:hover, .upload-zone.drag {
  border-color: var(--c);
  background: rgba(6,182,212,0.06);
  transform: scale(1.01);
}

.upload-zone input {
  position: absolute; inset: 0;
  opacity: 0; cursor: pointer;
  width: 100%; height: 100%;
}

.upload-glow {
  width: 56px; height: 56px;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(139,92,246,0.3), rgba(6,182,212,0.3));
  display: flex; align-items: center; justify-content: center;
  margin: 0 auto 14px;
  font-size: 26px;
  position: relative;
}

.upload-glow::after {
  content: '';
  position: absolute; inset: -4px;
  border-radius: 20px;
  background: linear-gradient(135deg, rgba(139,92,246,0.15), rgba(6,182,212,0.15));
  filter: blur(8px);
  z-index: -1;
}

.upload-title { font-size: 15px; font-weight: 700; margin-bottom: 4px; }
.upload-sub { font-size: 12px; color: var(--muted); }

.file-pill {
  display: none;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  background: rgba(139,92,246,0.08);
  border: 1px solid rgba(139,92,246,0.2);
  border-radius: 12px;
  margin-top: 12px;
}
.file-pill.show { display: flex; }
.file-pill-icon { font-size: 20px; }
.file-pill-info { flex: 1; min-width: 0; }
.file-pill-name { font-size: 12px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.file-pill-size { font-size: 11px; color: var(--muted); }
.file-pill-remove { background: none; border: none; color: var(--muted); cursor: pointer; font-size: 16px; padding: 2px 6px; border-radius: 6px; transition: background 0.2s; }
.file-pill-remove:hover { background: rgba(255,255,255,0.05); }

/* Sliders */
.slider-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 6px;
}

.slider-label { font-size: 14px; font-weight: 700; }
.slider-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }

.slider-chip {
  font-size: 15px;
  font-weight: 800;
  background: linear-gradient(135deg, var(--p), var(--c));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  min-width: 48px;
  text-align: right;
}

.slider-track {
  position: relative;
  margin: 14px 0 8px;
}

input[type=range] {
  -webkit-appearance: none;
  width: 100%;
  height: 3px;
  background: rgba(255,255,255,0.06);
  border-radius: 4px;
  outline: none;
  cursor: pointer;
}

input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 24px; height: 24px;
  background: linear-gradient(135deg, var(--p), var(--c));
  border-radius: 50%;
  border: 3px solid var(--bg);
  box-shadow: 0 0 12px rgba(139,92,246,0.5), 0 0 24px rgba(6,182,212,0.2);
  cursor: grab;
  transition: box-shadow 0.2s;
}

input[type=range]:active::-webkit-slider-thumb {
  cursor: grabbing;
  box-shadow: 0 0 20px rgba(139,92,246,0.7), 0 0 40px rgba(6,182,212,0.3);
}

.slider-limits {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: var(--muted);
  font-weight: 500;
}

/* Stats grid */
.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 8px;
}

.stat-cell {
  background: rgba(139,92,246,0.05);
  border: 1px solid rgba(139,92,246,0.1);
  border-radius: 12px;
  padding: 12px 8px;
  text-align: center;
}

.stat-cell-label {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 6px;
}

.stat-cell-value {
  font-size: 20px;
  font-weight: 900;
  background: linear-gradient(135deg, var(--p), var(--c));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1;
}

/* CTA Button */
.btn-wrap { padding: 0 16px; margin-top: 4px; }

.btn-cta {
  width: 100%;
  padding: 18px;
  background: linear-gradient(135deg, var(--p2), var(--p), var(--c2));
  background-size: 200% 200%;
  animation: gradshift 3s ease infinite;
  border: none;
  border-radius: 18px;
  color: #fff;
  font-size: 16px;
  font-weight: 800;
  cursor: pointer;
  letter-spacing: 0.3px;
  position: relative;
  overflow: hidden;
  transition: transform 0.15s, opacity 0.2s;
  box-shadow: 0 8px 32px rgba(139,92,246,0.35), 0 2px 8px rgba(6,182,212,0.2);
}

.btn-cta::after {
  content: '';
  position: absolute;
  top: 0; left: -100%;
  width: 100%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent);
  transition: left 0.5s;
}

.btn-cta:not(:disabled):hover::after { left: 100%; }
.btn-cta:active { transform: scale(0.97); }
.btn-cta:disabled { opacity: 0.35; cursor: not-allowed; animation: none; background: #1a1a2e; box-shadow: none; }

@keyframes gradshift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.btn-cta-label { position: relative; z-index: 1; }

/* Error */
.error-box {
  margin: 12px 16px 0;
  padding: 14px 16px;
  background: rgba(239,68,68,0.08);
  border: 1px solid rgba(239,68,68,0.25);
  border-radius: 12px;
  color: #fca5a5;
  font-size: 13px;
  display: none;
}
.error-box.show { display: block; }

/* Progress */
.progress-card { display: none; }
.progress-card.show { display: block; }

.progress-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 4px;
}

.progress-sub {
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 16px;
}

.progress-track {
  height: 6px;
  background: rgba(255,255,255,0.05);
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 16px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--p2), var(--p), var(--c));
  background-size: 200% 100%;
  animation: shimmer 1.5s linear infinite;
  border-radius: 6px;
  width: 0%;
  transition: width 0.5s ease;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.progress-steps {
  display: flex;
  justify-content: space-between;
}

.progress-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  flex: 1;
}

.step-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: rgba(255,255,255,0.1);
  transition: all 0.3s;
}

.progress-step.active .step-dot {
  background: linear-gradient(135deg, var(--p), var(--c));
  box-shadow: 0 0 8px rgba(139,92,246,0.6);
}

.progress-step.done .step-dot {
  background: #4ade80;
  box-shadow: 0 0 8px rgba(74,222,128,0.4);
}

.step-name {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  color: var(--muted);
  transition: color 0.3s;
}

.progress-step.active .step-name { color: var(--p); }
.progress-step.done .step-name { color: #4ade80; }

/* Download */
.download-card { display: none; }
.download-card.show { display: block; }

.download-success {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.success-icon {
  width: 44px; height: 44px;
  border-radius: 12px;
  background: rgba(74,222,128,0.15);
  border: 1px solid rgba(74,222,128,0.3);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.success-text { font-size: 14px; font-weight: 700; color: #4ade80; }
.success-sub { font-size: 12px; color: var(--muted); margin-top: 2px; }

.btn-download {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  padding: 16px;
  background: rgba(74,222,128,0.1);
  border: 1px solid rgba(74,222,128,0.3);
  border-radius: 14px;
  color: #4ade80;
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.2s;
  margin-bottom: 10px;
}

.btn-download:hover {
  background: rgba(74,222,128,0.15);
  border-color: rgba(74,222,128,0.5);
}

.btn-again {
  width: 100%;
  padding: 14px;
  background: none;
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 14px;
  color: var(--muted);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  font-family: 'Inter', sans-serif;
}

.btn-again:hover {
  border-color: rgba(255,255,255,0.12);
  color: var(--text);
}

/* Bottom safe area */
.safe-bottom { height: env(safe-area-inset-bottom, 20px); }
</style>
</head>
<body>
<div class="wrap">

<header>
  <img src="/logo" alt="Splitz" class="logo-img">
  <div class="badge">by Empire</div>
</header>

<div class="hero">
  <div class="hero-title">Video Shuffler</div>
  <div class="hero-steps">
    <div class="step"><div class="step-icon">📤</div> Upload</div>
    <div class="dot"></div>
    <div class="step"><div class="step-icon">✂️</div> Chop</div>
    <div class="dot"></div>
    <div class="step"><div class="step-icon">🔀</div> Shuffle</div>
    <div class="dot"></div>
    <div class="step"><div class="step-icon">⬇️</div> Download</div>
  </div>
</div>

<!-- Upload -->
<div class="card">
  <div class="card-eyebrow">Your Video</div>
  <div class="upload-zone" id="uploadZone">
    <input type="file" id="fileInput" accept="video/*">
    <div class="upload-glow">🎬</div>
    <div class="upload-title">Tap to select video</div>
    <div class="upload-sub">MP4, MOV, AVI — up to 500MB</div>
  </div>
  <div class="file-pill" id="filePill">
    <div class="file-pill-icon">🎥</div>
    <div class="file-pill-info">
      <div class="file-pill-name" id="fileName">—</div>
      <div class="file-pill-size" id="fileSize">—</div>
    </div>
    <button class="file-pill-remove" id="fileRemove">✕</button>
  </div>
</div>

<!-- Clip Length -->
<div class="card">
  <div class="card-eyebrow">Clip Length</div>
  <div class="slider-header">
    <div>
      <div class="slider-label">Duration per clip</div>
      <div class="slider-sub">Shorter = chaotic · Longer = cinematic</div>
    </div>
    <div class="slider-chip" id="clipVal">3s</div>
  </div>
  <div class="slider-track">
    <input type="range" id="clipSlider" min="2" max="30" value="3" step="1">
  </div>
  <div class="slider-limits"><span>2s</span><span>30s</span></div>
</div>

<!-- Output Duration -->
<div class="card">
  <div class="card-eyebrow">Output Length</div>
  <div class="slider-header">
    <div>
      <div class="slider-label">Final video duration</div>
      <div class="slider-sub">Clips loop to fill the target length</div>
    </div>
    <div class="slider-chip" id="durationVal">5:00</div>
  </div>
  <div class="slider-track">
    <input type="range" id="durationSlider" min="4" max="10" value="5" step="0.5">
  </div>
  <div class="slider-limits"><span>4 min</span><span>10 min</span></div>
</div>

<!-- Stats -->
<div class="card">
  <div class="card-eyebrow">Preview</div>
  <div class="stats-grid">
    <div class="stat-cell">
      <div class="stat-cell-label">Output</div>
      <div class="stat-cell-value" id="statDuration">5:00</div>
    </div>
    <div class="stat-cell">
      <div class="stat-cell-label">Clip</div>
      <div class="stat-cell-value" id="statClip">3s</div>
    </div>
    <div class="stat-cell">
      <div class="stat-cell-label">Clips</div>
      <div class="stat-cell-value" id="statClips">100</div>
    </div>
  </div>
</div>

<!-- Process -->
<div class="btn-wrap">
  <button class="btn-cta" id="processBtn" disabled>
    <span class="btn-cta-label">Upload a video first</span>
  </button>
</div>

<div class="error-box" id="errorBox"></div>

<!-- Progress -->
<div class="card progress-card" id="progressCard" style="margin-top:12px">
  <div class="card-eyebrow">Processing</div>
  <div class="progress-label" id="progressLabel">Starting...</div>
  <div class="progress-sub" id="progressSub">Keep this tab open</div>
  <div class="progress-track">
    <div class="progress-fill" id="progressFill"></div>
  </div>
  <div class="progress-steps">
    <div class="progress-step" id="ps1"><div class="step-dot"></div><div class="step-name">Upload</div></div>
    <div class="progress-step" id="ps2"><div class="step-dot"></div><div class="step-name">Cut</div></div>
    <div class="progress-step" id="ps3"><div class="step-dot"></div><div class="step-name">Shuffle</div></div>
    <div class="progress-step" id="ps4"><div class="step-dot"></div><div class="step-name">Stitch</div></div>
    <div class="progress-step" id="ps5"><div class="step-dot"></div><div class="step-name">Done</div></div>
  </div>
</div>

<!-- Download -->
<div class="card download-card" id="downloadCard" style="margin-top:12px">
  <div class="download-success">
    <div class="success-icon">✅</div>
    <div>
      <div class="success-text">Video ready!</div>
      <div class="success-sub">Your shuffled video is ready to download</div>
    </div>
  </div>
  <a class="btn-download" id="downloadBtn" href="#">
    ⬇️ Download Video
  </a>
  <button class="btn-again" id="againBtn">← Process another video</button>
</div>

<div class="safe-bottom"></div>
</div>

<script>
let selectedFile = null;
const fileInput = document.getElementById('fileInput');
const filePill = document.getElementById('filePill');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const processBtn = document.getElementById('processBtn');
const clipSlider = document.getElementById('clipSlider');
const durationSlider = document.getElementById('durationSlider');
const errorBox = document.getElementById('errorBox');

function fmt(mins) {
  const m = Math.floor(mins);
  const s = Math.round((mins - m) * 60);
  return m + ':' + s.toString().padStart(2,'0');
}

function updateStats() {
  const clip = parseInt(clipSlider.value);
  const dur = parseFloat(durationSlider.value);
  const clips = Math.ceil((dur * 60) / clip);
  document.getElementById('clipVal').textContent = clip + 's';
  document.getElementById('durationVal').textContent = fmt(dur);
  document.getElementById('statDuration').textContent = fmt(dur);
  document.getElementById('statClip').textContent = clip + 's';
  document.getElementById('statClips').textContent = clips;
}

clipSlider.addEventListener('input', updateStats);
durationSlider.addEventListener('input', updateStats);
updateStats();

fileInput.addEventListener('change', e => {
  const f = e.target.files[0];
  if (!f) return;
  selectedFile = f;
  fileName.textContent = f.name;
  fileSize.textContent = (f.size/(1024*1024)).toFixed(1) + ' MB';
  filePill.classList.add('show');
  processBtn.disabled = false;
  processBtn.querySelector('.btn-cta-label').textContent = '🔀 Chop & Shuffle';
  errorBox.classList.remove('show');
});

document.getElementById('fileRemove').addEventListener('click', () => {
  selectedFile = null;
  fileInput.value = '';
  filePill.classList.remove('show');
  processBtn.disabled = true;
  processBtn.querySelector('.btn-cta-label').textContent = 'Upload a video first';
});

const uploadZone = document.getElementById('uploadZone');
uploadZone.addEventListener('dragover', e => { e.preventDefault(); uploadZone.classList.add('drag'); });
uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag'));
uploadZone.addEventListener('drop', e => {
  e.preventDefault();
  uploadZone.classList.remove('drag');
  const f = e.dataTransfer.files[0];
  if (f && f.type.startsWith('video/')) {
    selectedFile = f;
    fileName.textContent = f.name;
    fileSize.textContent = (f.size/(1024*1024)).toFixed(1) + ' MB';
    filePill.classList.add('show');
    processBtn.disabled = false;
    processBtn.querySelector('.btn-cta-label').textContent = '🔀 Chop & Shuffle';
  }
});

function setStep(n, pct, label, sub) {
  document.getElementById('progressFill').style.width = pct + '%';
  document.getElementById('progressLabel').textContent = label;
  document.getElementById('progressSub').textContent = sub;
  for (let i = 1; i <= 5; i++) {
    const el = document.getElementById('ps' + i);
    el.className = 'progress-step' + (i < n ? ' done' : i === n ? ' active' : '');
  }
}

processBtn.addEventListener('click', async () => {
  if (!selectedFile) return;
  document.getElementById('progressCard').classList.add('show');
  document.getElementById('downloadCard').classList.remove('show');
  errorBox.classList.remove('show');
  processBtn.disabled = true;
  processBtn.querySelector('.btn-cta-label').textContent = 'Processing...';

  setStep(1, 5, 'Uploading...', 'Sending your video to the server');

  const formData = new FormData();
  formData.append('video', selectedFile);
  formData.append('clip_length', clipSlider.value);
  formData.append('output_duration', parseFloat(durationSlider.value) * 60);

  let prog = 5;
  const ticker = setInterval(() => {
    if (prog < 88) {
      prog += Math.random() * 2.5;
      const p = Math.min(prog, 88);
      if (p < 25) setStep(1, p, 'Uploading...', 'Sending your video to the server');
      else if (p < 50) setStep(2, p, 'Cutting clips...', 'Slicing video into ' + clipSlider.value + 's pieces');
      else if (p < 70) setStep(3, p, 'Shuffling...', 'Randomizing clip order');
      else setStep(4, p, 'Stitching...', 'Building your final video');
    }
  }, 700);

  try {
    const res = await fetch('/process', { method: 'POST', body: formData });
    const data = await res.json();
    clearInterval(ticker);
    if (!res.ok || data.error) throw new Error(data.error || 'Processing failed');
    
    const jobId = data.job_id;
    
    // Poll for completion
    const poll = setInterval(async () => {
      try {
        const sr = await fetch('/status/' + jobId);
        const sd = await sr.json();
        if (sd.status === 'done') {
          clearInterval(poll);
          setStep(5, 100, 'Done!', 'Your video is ready');
          setTimeout(() => {
            document.getElementById('progressCard').classList.remove('show');
            document.getElementById('downloadCard').classList.add('show');
            document.getElementById('downloadBtn').href = '/download/' + jobId;
            processBtn.disabled = false;
            processBtn.querySelector('.btn-cta-label').textContent = '🔀 Chop & Shuffle';
          }, 800);
        } else if (sd.status === 'error') {
          clearInterval(poll);
          throw new Error(sd.error || 'Processing failed');
        }
      } catch(e) {
        if (e.message && e.message !== 'Failed to fetch') {
          clearInterval(poll);
          document.getElementById('progressCard').classList.remove('show');
          errorBox.textContent = '❌ ' + e.message;
          errorBox.classList.add('show');
          processBtn.disabled = false;
          processBtn.querySelector('.btn-cta-label').textContent = '🔀 Chop & Shuffle';
        }
      }
    }, 3000);
    
    // Continue fake progress while polling
    const poller = setInterval(() => {
      if (prog < 88) {
        prog += Math.random() * 1.5;
        const p = Math.min(prog, 88);
        if (p < 25) setStep(1, p, 'Uploading...', 'Sending your video to the server');
        else if (p < 50) setStep(2, p, 'Cutting clips...', 'Slicing video into ' + clipSlider.value + 's pieces');
        else if (p < 70) setStep(3, p, 'Shuffling...', 'Randomizing clip order');
        else setStep(4, p, 'Stitching...', 'Building your final video');
      }
    }, 2000);
    
  } catch (err) {
    clearInterval(ticker);
    document.getElementById('progressCard').classList.remove('show');
    errorBox.textContent = '❌ ' + err.message;
    errorBox.classList.add('show');
    processBtn.disabled = false;
    processBtn.querySelector('.btn-cta-label').textContent = '🔀 Chop & Shuffle';
  }
});

document.getElementById('againBtn').addEventListener('click', () => {
  document.getElementById('downloadCard').classList.remove('show');
  selectedFile = null;
  fileInput.value = '';
  filePill.classList.remove('show');
  processBtn.disabled = true;
  processBtn.querySelector('.btn-cta-label').textContent = 'Upload a video first';
});
</script>
</body>
</html>"""


def get_video_duration(path):
    result = subprocess.run([
        'ffprobe', '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        path
    ], capture_output=True, text=True)
    return float(result.stdout.strip())


def cut_and_shuffle(input_path, clip_length, output_duration, job_id):
    duration = get_video_duration(input_path)
    clips_dir = os.path.join(UPLOAD_FOLDER, job_id)
    os.makedirs(clips_dir, exist_ok=True)
    num_source_clips = math.floor(duration / clip_length)
    if num_source_clips < 1:
        raise ValueError("Video too short for selected clip length")
    clips_needed = math.ceil(output_duration / clip_length)
    clip_paths = []
    for i in range(num_source_clips):
        start = i * clip_length
        clip_path = os.path.join(clips_dir, f'clip_{i:04d}.mp4')
        subprocess.run([
            'ffmpeg', '-y', '-ss', str(start), '-i', input_path,
            '-t', str(clip_length), '-an', '-c', 'copy',
            '-avoid_negative_ts', 'make_zero', clip_path
        ], capture_output=True)
        if os.path.exists(clip_path):
            clip_paths.append(clip_path)
    if not clip_paths:
        raise ValueError("No clips were generated")
    random.shuffle(clip_paths)
    selected = []
    while len(selected) < clips_needed:
        pool = clip_paths.copy()
        random.shuffle(pool)
        selected.extend(pool)
    selected = selected[:clips_needed]
    concat_file = os.path.join(clips_dir, 'concat.txt')
    with open(concat_file, 'w') as f:
        for p in selected:
            f.write(f"file '{p}'\n")
    output_path = os.path.join(OUTPUT_FOLDER, f'{job_id}_output.mp4')
    subprocess.run([
        'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
        '-i', concat_file, '-c', 'copy', '-an', output_path
    ], capture_output=True)
    import shutil
    shutil.rmtree(clips_dir, ignore_errors=True)
    return output_path


@app.route('/')
def index():
    return Response(HTML, mimetype='text/html')


@app.route('/logo')
def logo():
    if LOGO_B64:
        img_data = base64.b64decode(LOGO_B64)
        return Response(img_data, mimetype='image/png')
    return '', 404


# In-memory job status store
jobs = {}

def process_video_bg(job_id, input_path, clip_length, output_duration):
    jobs[job_id] = {'status': 'processing', 'progress': 5}
    try:
        cut_and_shuffle(input_path, clip_length, output_duration, job_id)
        if os.path.exists(input_path):
            os.remove(input_path)
        jobs[job_id] = {'status': 'done', 'progress': 100}
    except Exception as e:
        if os.path.exists(input_path):
            os.remove(input_path)
        jobs[job_id] = {'status': 'error', 'error': str(e)}

@app.route('/process', methods=['POST'])
def process():
    if 'video' not in request.files:
        return jsonify({'error': 'No video uploaded'}), 400
    file = request.files['video']
    clip_length = float(request.form.get('clip_length', 3))
    output_duration = float(request.form.get('output_duration', 300))
    if clip_length < 2:
        return jsonify({'error': 'Clip length must be at least 2 seconds'}), 400
    if output_duration < 240 or output_duration > 600:
        return jsonify({'error': 'Output duration must be between 4 and 10 minutes'}), 400
    job_id = str(uuid.uuid4())
    filename = secure_filename(file.filename)
    input_path = os.path.join(UPLOAD_FOLDER, f'{job_id}_{filename}')
    file.save(input_path)
    import threading
    t = threading.Thread(target=process_video_bg, args=(job_id, input_path, clip_length, output_duration))
    t.daemon = True
    t.start()
    return jsonify({'job_id': job_id, 'status': 'processing'})

@app.route('/status/<job_id>')
def status(job_id):
    job_id = job_id.replace('..', '').replace('/', '')
    job = jobs.get(job_id)
    if not job:
        return jsonify({'status': 'not_found'}), 404
    return jsonify(job)


@app.route('/download/<job_id>')
def download(job_id):
    job_id = job_id.replace('..', '').replace('/', '')
    output_path = os.path.join(OUTPUT_FOLDER, f'{job_id}_output.mp4')
    if not os.path.exists(output_path):
        return jsonify({'error': 'File not found'}), 404
    return send_file(output_path, as_attachment=True, download_name='splitz_output.mp4')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
