#!/usr/bin/env python3
"""
GARGANTUA V2 application-layer rewrite.

This script rewrites:
    gargantua/index.html
    gargantua/styles.css
    gargantua/js/main.js

It preserves:
    gargantua/js/shaders.js
    gargantua/vendor/
    gargantua/assets/

Before overwriting, existing files are copied to:
    gargantua/backup-v1/

Usage:
    python rewrite_gargantua_v2.py
    cd gargantua
    python -m http.server 8080
"""

from pathlib import Path
import shutil
import sys
import textwrap

ROOT = Path("gargantua")
BACKUP = ROOT / "backup-v1"

INDEX_HTML = r'''
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta
    name="viewport"
    content="width=device-width,initial-scale=1,viewport-fit=cover"
  >
  <meta name="theme-color" content="#000000">
  <title>GARGANTUA — Schwarzschild Black Hole Raytracer</title>

  <link rel="stylesheet" href="./styles.css">

  <script type="importmap">
  {
    "imports": {
      "three": "./vendor/three.module.js",
      "three/addons/": "./vendor/addons/"
    }
  }
  </script>
</head>

<body>
  <canvas
    id="viewport"
    aria-label="Schwarzschild black hole raytracer"
  ></canvas>

  <!--
    不依赖 hidden 的浏览器默认样式。
    每个覆盖层都使用明确的 CSS 状态类控制。
  -->
  <section id="loading" class="overlay overlay--visible">
    <div class="loader"></div>
    <h1>GARGANTUA</h1>
    <p id="loading-detail">BOOTSTRAPPING RENDERER</p>
  </section>

  <section id="fatal" class="overlay overlay--hidden" role="alert">
    <div class="fatal-card">
      <p class="fatal-kicker">GARGANTUA RUNTIME DIAGNOSTICS</p>
      <h1 id="fatal-title">INITIALIZATION FAILURE</h1>
      <p id="fatal-message">未知错误</p>

      <pre id="fatal-details"></pre>

      <div class="fatal-actions">
        <button id="retry-button">RETRY</button>
        <button id="copy-error-button">COPY ERROR</button>
        <button id="safe-mode-button">SAFE MODE</button>
      </div>
    </div>
  </section>

  <header id="topbar" class="ui-layer">
    <div class="brand">
      <strong>GARGANTUA</strong>
      <span>SCHWARZSCHILD NULL-GEODESIC RAYTRACER / V2</span>
    </div>

    <div class="top-actions interactive">
      <button id="quality-button">HIGH</button>
      <button id="music-button">MUSIC OFF</button>
      <button id="panel-button">PARAMETERS</button>
    </div>
  </header>

  <aside id="panel" class="interactive">
    <header class="panel-header">
      <div>
        <strong>PHYSICAL / OPTICAL PARAMETERS</strong>
        <small>21 LIVE CONTROLS</small>
      </div>
      <button id="panel-close" aria-label="关闭参数面板">×</button>
    </header>

    <div id="controls"></div>

    <footer class="panel-footer">
      <button id="reset-button">RESET</button>
      <button id="save-button">SAVE</button>
    </footer>
  </aside>

  <nav id="presets" class="ui-layer interactive">
    <button data-view="0">
      <b>01</b>
      <span>APPROACH</span>
    </button>
    <button data-view="1">
      <b>02</b>
      <span>EDGE</span>
    </button>
    <button data-view="2">
      <b>03</b>
      <span>POLAR</span>
    </button>
    <button data-view="3">
      <b>04</b>
      <span>PHOTON SPHERE</span>
    </button>
  </nav>

  <section id="hud" class="ui-layer">
    <div class="reticle"></div>

    <div class="hud-column hud-left">
      <div><span>METRIC</span><b>SCHWARZSCHILD</b></div>
      <div><span>INTEGRATOR</span><b>SYMPLECTIC RK2</b></div>
      <div><span>FRAME</span><b id="fps-label">-- FPS</b></div>
      <div><span>GPU</span><b id="gpu-label">DETECTING</b></div>
    </div>

    <div class="hud-column hud-right">
      <div><span>VIEW</span><b id="view-label">APPROACH</b></div>
      <div><span>QUALITY</span><b id="quality-label">HIGH</b></div>
      <div><span>DEBUG</span><b id="debug-label">BEAUTY</b></div>
      <div><span>STATUS</span><b id="status-label">STARTING</b></div>
    </div>

    <div class="shortcuts">
      <span>DRAG ORBIT</span>
      <span>WHEEL ZOOM</span>
      <span>SPACE CINEMA</span>
      <span>ALT+0–9 DEBUG</span>
      <span>1–4 VIEW</span>
      <span>S SCREENSHOT</span>
    </div>
  </section>

  <div id="cinema-label" class="floating-label">
    CINEMATIC AUTOPILOT
  </div>

  <div id="debug-label-banner" class="floating-label">
    DEBUG VIEW
  </div>

  <div id="toast"></div>

  <audio
    id="ambient"
    src="./assets/ambient.wav"
    preload="none"
    loop
  ></audio>

  <script type="module" src="./js/main.js"></script>
</body>
</html>
'''

STYLES_CSS = r'''
:root {
  color-scheme: dark;
  --background: #000;
  --surface: rgba(4, 8, 14, 0.88);
  --surface-strong: rgba(2, 5, 10, 0.97);
  --text: #eaf2ff;
  --muted: #758191;
  --line: rgba(160, 196, 240, 0.2);
  --warm: #ffd3a0;
  --error: #ff958c;
}

* {
  box-sizing: border-box;
}

html,
body {
  width: 100%;
  height: 100%;
  margin: 0;
  overflow: hidden;
  background: var(--background);
  color: var(--text);
  font-family:
    Inter,
    ui-monospace,
    SFMono-Regular,
    Menlo,
    Consolas,
    monospace;
}

button,
input {
  font: inherit;
}

button {
  padding: 9px 12px;
  border: 1px solid var(--line);
  background: rgba(7, 12, 20, 0.76);
  color: var(--text);
  cursor: pointer;
  letter-spacing: 0.09em;
}

button:hover {
  border-color: rgba(255, 211, 160, 0.65);
  color: #fff3e4;
}

button:focus-visible,
input:focus-visible {
  outline: 2px solid rgba(255, 211, 160, 0.7);
  outline-offset: 2px;
}

#viewport {
  position: fixed;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
  background: #000;
  touch-action: none;
}

/*
  覆盖层状态完全由 class 控制。
  不再依赖 hidden，因此不会被 display:grid 意外覆盖。
*/
.overlay {
  position: fixed;
  z-index: 1000;
  inset: 0;
  place-items: center;
  align-content: center;
  padding: 24px;
  background: #010205;
  text-align: center;
}

.overlay--visible {
  display: grid;
}

.overlay--hidden {
  display: none !important;
}

#loading h1 {
  margin: 12px 0 0;
  padding-left: 0.35em;
  font-size: clamp(24px, 5vw, 54px);
  letter-spacing: 0.35em;
}

#loading p {
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.2em;
}

.loader {
  width: 48px;
  height: 48px;
  border: 1px solid rgba(255, 255, 255, 0.13);
  border-top-color: var(--warm);
  border-radius: 50%;
  animation: spin 900ms linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.fatal-card {
  width: min(760px, 100%);
  padding: clamp(22px, 4vw, 42px);
  border: 1px solid rgba(255, 149, 140, 0.28);
  background: rgba(5, 8, 14, 0.92);
  text-align: left;
}

.fatal-kicker {
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 0.19em;
}

#fatal-title {
  margin: 14px 0;
  color: var(--error);
  font-size: clamp(20px, 4vw, 36px);
  letter-spacing: 0.13em;
}

#fatal-message {
  color: #d7e0eb;
  line-height: 1.7;
}

#fatal-details {
  max-height: 240px;
  margin: 20px 0;
  padding: 14px;
  overflow: auto;
  border: 1px solid var(--line);
  background: #020409;
  color: #8995a4;
  font-size: 11px;
  line-height: 1.55;
  white-space: pre-wrap;
}

.fatal-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ui-layer {
  position: fixed;
  z-index: 10;
  pointer-events: none;
}

.interactive {
  pointer-events: auto;
}

#topbar {
  top: 0;
  right: 0;
  left: 0;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 18px 22px 45px;
  background:
    linear-gradient(to bottom, rgba(0, 0, 0, 0.65), transparent);
}

.brand {
  display: grid;
  gap: 4px;
  text-shadow: 0 2px 18px #000;
}

.brand strong {
  font-size: 17px;
  letter-spacing: 0.33em;
}

.brand span {
  color: #7e8998;
  font-size: 8px;
  letter-spacing: 0.16em;
}

.top-actions {
  display: flex;
  gap: 7px;
}

.top-actions button {
  min-width: 88px;
  font-size: 9px;
  backdrop-filter: blur(12px);
}

#panel {
  position: fixed;
  z-index: 50;
  top: 0;
  right: 0;
  width: min(390px, 94vw);
  height: 100%;
  padding: 18px;
  overflow-y: auto;
  border-left: 1px solid var(--line);
  background:
    linear-gradient(
      145deg,
      rgba(8, 13, 21, 0.97),
      rgba(2, 4, 8, 0.95)
    );
  box-shadow: -30px 0 90px rgba(0, 0, 0, 0.55);
  backdrop-filter: blur(20px);
  transform: translateX(102%);
  transition: transform 280ms ease;
}

#panel.open {
  transform: translateX(0);
}

.panel-header {
  position: sticky;
  z-index: 2;
  top: -18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -18px -18px 18px;
  padding: 18px;
  border-bottom: 1px solid var(--line);
  background: rgba(4, 8, 14, 0.96);
}

.panel-header strong {
  display: block;
  font-size: 10px;
  letter-spacing: 0.1em;
}

.panel-header small {
  display: block;
  margin-top: 5px;
  color: var(--muted);
  font-size: 8px;
  letter-spacing: 0.15em;
}

#panel-close {
  width: 34px;
  height: 34px;
  padding: 0;
  font-size: 20px;
}

.control {
  margin-bottom: 16px;
}

.control-header {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
  margin-bottom: 7px;
}

.control label {
  color: #adb7c4;
  font-size: 9px;
  letter-spacing: 0.09em;
}

.control output {
  min-width: 70px;
  color: var(--warm);
  font-size: 9px;
  text-align: right;
}

.control input {
  width: 100%;
  height: 3px;
  appearance: none;
  border: 0;
  background: #27313e;
}

.control input::-webkit-slider-thumb {
  width: 13px;
  height: 13px;
  appearance: none;
  border-radius: 50%;
  background: var(--warm);
  box-shadow: 0 0 15px rgba(255, 188, 112, 0.55);
}

.control input::-moz-range-thumb {
  width: 13px;
  height: 13px;
  border: 0;
  border-radius: 50%;
  background: var(--warm);
}

.panel-footer {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding-bottom: 20px;
}

#presets {
  bottom: 48px;
  left: 22px;
  display: grid;
  grid-template-columns: repeat(4, minmax(95px, 1fr));
  gap: 6px;
}

#presets button {
  min-width: 108px;
  padding: 9px 11px;
  text-align: left;
  backdrop-filter: blur(10px);
}

#presets b {
  display: block;
  color: var(--warm);
  font-size: 8px;
}

#presets span {
  display: block;
  margin-top: 4px;
  font-size: 8px;
}

#presets button.active {
  border-color: rgba(255, 211, 160, 0.72);
  background: rgba(63, 41, 27, 0.55);
}

#hud {
  inset: 0;
  transition: opacity 200ms ease;
}

#hud.hidden {
  opacity: 0;
}

.reticle {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 25px;
  height: 25px;
  transform: translate(-50%, -50%);
  opacity: 0.28;
}

.reticle::before,
.reticle::after {
  content: "";
  position: absolute;
  background: #d8e7f7;
}

.reticle::before {
  top: 50%;
  left: 0;
  width: 100%;
  height: 1px;
}

.reticle::after {
  top: 0;
  left: 50%;
  width: 1px;
  height: 100%;
}

.hud-column {
  position: absolute;
  top: 92px;
  display: grid;
  gap: 8px;
  font-size: 8px;
  letter-spacing: 0.09em;
  text-shadow: 0 2px 8px #000;
}

.hud-left {
  left: 22px;
}

.hud-right {
  right: 22px;
  text-align: right;
}

.hud-column div {
  display: flex;
  gap: 10px;
}

.hud-right div {
  justify-content: flex-end;
}

.hud-column span {
  color: #626e7d;
}

.hud-column b {
  color: #cdd8e5;
  font-weight: 500;
}

.shortcuts {
  position: absolute;
  bottom: 17px;
  left: 50%;
  display: flex;
  gap: 18px;
  transform: translateX(-50%);
  color: #697482;
  font-size: 7px;
  letter-spacing: 0.11em;
  white-space: nowrap;
}

.floating-label {
  position: fixed;
  z-index: 20;
  top: 88px;
  left: 50%;
  padding: 7px 10px;
  transform: translateX(-50%);
  border: 1px solid rgba(255, 211, 160, 0.25);
  background: rgba(0, 0, 0, 0.48);
  color: var(--warm);
  font-size: 8px;
  letter-spacing: 0.17em;
  opacity: 0;
  pointer-events: none;
  transition: opacity 200ms ease;
}

.floating-label.visible {
  opacity: 1;
}

#debug-label-banner {
  top: 120px;
  color: #9bd8ff;
}

#toast {
  position: fixed;
  z-index: 100;
  bottom: 92px;
  left: 50%;
  padding: 10px 15px;
  transform: translate(-50%, 12px);
  border: 1px solid var(--line);
  background: rgba(4, 8, 14, 0.9);
  color: #dde7f2;
  font-size: 9px;
  letter-spacing: 0.11em;
  opacity: 0;
  pointer-events: none;
  transition: 220ms ease;
}

#toast.visible {
  opacity: 1;
  transform: translate(-50%, 0);
}

@media (max-width: 760px) {
  #topbar {
    padding: 14px;
  }

  .brand span {
    display: none;
  }

  .top-actions button {
    min-width: 0;
    padding: 8px;
  }

  #music-button {
    display: none;
  }

  #presets {
    right: 9px;
    bottom: 32px;
    left: 9px;
    grid-template-columns: repeat(4, 1fr);
  }

  #presets button {
    min-width: 0;
    padding: 8px 4px;
    text-align: center;
  }

  #presets span {
    font-size: 6px;
  }

  .hud-column {
    top: 72px;
  }

  .hud-left {
    left: 12px;
  }

  .hud-right {
    right: 12px;
  }

  .shortcuts,
  .reticle {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0s !important;
    transition-duration: 0s !important;
  }
}
'''

MAIN_JS = r'''
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import {
  rayVertexShader,
  rayFragmentShader,
  postShader
} from "./shaders.js";

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

const canvas = $("#viewport");
const loading = $("#loading");
const loadingDetail = $("#loading-detail");
const fatal = $("#fatal");
const fatalTitle = $("#fatal-title");
const fatalMessage = $("#fatal-message");
const fatalDetails = $("#fatal-details");
const panel = $("#panel");
const controlsRoot = $("#controls");
const ambient = $("#ambient");

const STORAGE_KEY = "gargantua-v2-state";
const MAX_SHADER_STEPS = 720;

const query = new URLSearchParams(location.search);
const safeMode = query.get("safe") === "1";
const disablePost = query.get("post") === "0";

const defaults = {
  mass: 1,
  fov: 43,
  diskInner: 5.8,
  diskOuter: 18,
  diskThickness: 0.2,
  diskTemperature: 10500,
  diskBrightness: 3.4,
  turbulence: 0.82,
  rotation: 1,
  stars: 0.72,
  galaxy: 0.78,
  traceSteps: 420,
  stepScale: 1,
  bloomStrength: 1.15,
  bloomRadius: 0.52,
  bloomThreshold: 0.72,
  exposure: 1,
  vignette: 0.46,
  grain: 0.045,
  chromatic: 0.0012,
  cinemaSpeed: 0.16
};

const parameterDefinitions = [
  ["mass", "BLACK HOLE MASS M", 0.6, 1.8, 0.01, 2],
  ["fov", "CAMERA FIELD OF VIEW", 25, 75, 1, 0],
  ["diskInner", "DISK INNER RADIUS", 3.2, 9, 0.1, 1],
  ["diskOuter", "DISK OUTER RADIUS", 10, 30, 0.5, 1],
  ["diskThickness", "DISK OPTICAL THICKNESS", 0.03, 0.55, 0.01, 2],
  ["diskTemperature", "INNER DISK TEMPERATURE K", 3000, 18000, 100, 0],
  ["diskBrightness", "DISK EMISSION", 0.4, 7, 0.1, 1],
  ["turbulence", "MHD TURBULENCE", 0, 1.5, 0.01, 2],
  ["rotation", "DISK ROTATION RATE", 0, 2.5, 0.01, 2],
  ["stars", "STAR DENSITY", 0, 1, 0.01, 2],
  ["galaxy", "MILKY WAY INTENSITY", 0, 1.6, 0.01, 2],
  ["traceSteps", "GEODESIC STEPS", 120, 720, 10, 0],
  ["stepScale", "INTEGRATION STEP", 0.45, 1.5, 0.01, 2],
  ["bloomStrength", "HDR BLOOM STRENGTH", 0, 2.5, 0.01, 2],
  ["bloomRadius", "HDR BLOOM RADIUS", 0, 1, 0.01, 2],
  ["bloomThreshold", "HDR BLOOM THRESHOLD", 0, 2, 0.01, 2],
  ["exposure", "ACES EXPOSURE", 0.35, 2.2, 0.01, 2],
  ["vignette", "OPTICAL VIGNETTE", 0, 1, 0.01, 2],
  ["grain", "FILM GRAIN", 0, 0.16, 0.001, 3],
  ["chromatic", "CHROMATIC DISPERSION", 0, 0.006, 0.0001, 4],
  ["cinemaSpeed", "CINEMA LOOP SPEED", 0.03, 0.5, 0.01, 2]
];

const qualityProfiles = {
  Standard: {
    scale: 0.58,
    maxPixelRatio: 1.15,
    maxSteps: 240
  },
  High: {
    scale: 0.78,
    maxPixelRatio: 1.5,
    maxSteps: 420
  },
  Cinematic: {
    scale: 1,
    maxPixelRatio: 2,
    maxSteps: 700
  }
};

const debugNames = [
  "BEAUTY",
  "STEP HEATMAP",
  "EVENT HORIZON MASK",
  "DISK CROSSINGS",
  "GRAVITATIONAL REDSHIFT",
  "DOPPLER FACTOR",
  "MINIMUM RADIUS",
  "LENSED STAR FIELD",
  "DISK EMISSION",
  "RAY DIRECTION"
];

const views = [
  {
    name: "APPROACH",
    position: [0.4, 5.1, 15.8],
    target: [0, 0.25, 0]
  },
  {
    name: "EDGE",
    position: [13.5, 0.85, 4],
    target: [0, 0.1, 0]
  },
  {
    name: "POLAR",
    position: [0.5, 16.5, 2.2],
    target: [0, 0, 0]
  },
  {
    name: "PHOTON SPHERE",
    position: [7.9, 2, 7.4],
    target: [0, 0, 0]
  }
];

let parameters = { ...defaults };
let quality = safeMode ? "Standard" : "High";
let debugMode = 0;
let currentView = 0;
let cinema = !safeMode;
let panelOpen = false;
let hudVisible = true;
let contextLost = false;
let running = false;
let animationFrame = 0;
let transition = null;
let toastTimer = 0;

let renderer = null;
let gl = null;
let scene = null;
let screenCamera = null;
let virtualCamera = null;
let orbit = null;
let rayMaterial = null;
let composer = null;
let bloomPass = null;
let postPass = null;
let clock = null;

function setOverlay(element, visible) {
  element.classList.toggle("overlay--visible", visible);
  element.classList.toggle("overlay--hidden", !visible);
}

function setLoading(message) {
  loadingDetail.textContent = message;
  setOverlay(loading, true);
}

function hideLoading() {
  setOverlay(loading, false);
}

function normalizeError(error) {
  if (error instanceof Error) {
    return {
      name: error.name || "Error",
      message: error.message || String(error),
      stack: error.stack || ""
    };
  }

  return {
    name: "UnknownError",
    message: String(error ?? "未知错误"),
    stack: ""
  };
}

function showFatal(title, error, extra = "") {
  const normalized = normalizeError(error);

  fatalTitle.textContent = title;
  fatalMessage.textContent = normalized.message;

  fatalDetails.textContent = [
    `URL: ${location.href}`,
    `Browser: ${navigator.userAgent}`,
    `Secure context: ${window.isSecureContext}`,
    `WebGL API: ${Boolean(window.WebGLRenderingContext)}`,
    `WebGL2 API: ${Boolean(window.WebGL2RenderingContext)}`,
    `Safe mode: ${safeMode}`,
    `Post processing disabled: ${disablePost}`,
    "",
    extra,
    normalized.stack
  ]
    .filter(Boolean)
    .join("\n");

  hideLoading();
  setOverlay(fatal, true);

  $("#status-label").textContent = "FAILED";
}

function hideFatal() {
  setOverlay(fatal, false);
}

function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.classList.add("visible");

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    element.classList.remove("visible");
  }, 1800);
}

function loadState() {
  try {
    const state = JSON.parse(localStorage.getItem(STORAGE_KEY));

    if (!state) {
      return;
    }

    parameters = {
      ...defaults,
      ...(state.parameters || {})
    };

    if (!safeMode && qualityProfiles[state.quality]) {
      quality = state.quality;
    }

    if (Number.isInteger(state.debugMode)) {
      debugMode = THREE.MathUtils.clamp(state.debugMode, 0, 9);
    }
  } catch (error) {
    console.warn("无法读取保存状态，已使用默认值：", error);
  }
}

function saveState(showMessage = false) {
  try {
    const state = {
      parameters,
      quality,
      debugMode,
      camera: virtualCamera?.position.toArray() ?? null,
      target: orbit?.target.toArray() ?? null
    };

    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));

    if (showMessage) {
      toast("STATE SAVED");
    }
  } catch (error) {
    console.warn("状态保存失败：", error);
  }
}

function formatParameter(key, value, precision) {
  if (key === "diskTemperature") {
    return `${Math.round(value)} K`;
  }

  if (key === "fov") {
    return `${Math.round(value)}°`;
  }

  return Number(value).toFixed(precision);
}

function createControls() {
  controlsRoot.replaceChildren();

  for (const definition of parameterDefinitions) {
    const [key, title, min, max, step, precision] = definition;

    const wrapper = document.createElement("div");
    wrapper.className = "control";

    const header = document.createElement("div");
    header.className = "control-header";

    const label = document.createElement("label");
    label.htmlFor = `parameter-${key}`;
    label.textContent = title;

    const output = document.createElement("output");
    output.textContent = formatParameter(
      key,
      parameters[key],
      precision
    );

    const input = document.createElement("input");
    input.type = "range";
    input.id = `parameter-${key}`;
    input.min = String(min);
    input.max = String(max);
    input.step = String(step);
    input.value = String(parameters[key]);

    input.addEventListener("input", () => {
      parameters[key] = Number(input.value);

      output.textContent = formatParameter(
        key,
        parameters[key],
        precision
      );

      applyParameters();
      saveState();
    });

    header.append(label, output);
    wrapper.append(header, input);
    controlsRoot.append(wrapper);
  }
}

function syncControls() {
  for (const definition of parameterDefinitions) {
    const [key, , , , , precision] = definition;
    const input = $(`#parameter-${key}`);

    if (!input) {
      continue;
    }

    input.value = String(parameters[key]);

    const output = input
      .closest(".control")
      .querySelector("output");

    output.textContent = formatParameter(
      key,
      parameters[key],
      precision
    );
  }
}

function detectWebGL2() {
  if (!window.WebGL2RenderingContext) {
    throw new Error(
      "浏览器没有提供 WebGL2RenderingContext。请更新浏览器。"
    );
  }

  /*
    直接在最终渲染 Canvas 上创建上下文。
    不在临时 Canvas 创建后传给另一个 Canvas。
  */
  const context = canvas.getContext("webgl2", {
    alpha: false,
    antialias: false,
    depth: true,
    stencil: false,
    premultipliedAlpha: false,
    preserveDrawingBuffer: true,
    powerPreference: safeMode ? "default" : "high-performance",
    failIfMajorPerformanceCaveat: false
  });

  if (!context) {
    throw new Error(
      "主画布无法创建 WebGL 2 上下文。浏览器虽然报告支持 WebGL 2，" +
      "但当前页面、WebView、iframe、GPU 进程或上下文数量可能阻止了创建。"
    );
  }

  return context;
}

function readGPUName(context) {
  try {
    const extension = context.getExtension(
      "WEBGL_debug_renderer_info"
    );

    if (!extension) {
      return "WEBGL 2";
    }

    return context.getParameter(
      extension.UNMASKED_RENDERER_WEBGL
    ) || "WEBGL 2";
  } catch {
    return "WEBGL 2";
  }
}

function createRenderer() {
  gl = detectWebGL2();

  renderer = new THREE.WebGLRenderer({
    canvas,
    context: gl,
    antialias: false,
    alpha: false,
    depth: true,
    stencil: false,
    powerPreference: safeMode ? "default" : "high-performance",
    preserveDrawingBuffer: true
  });

  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = parameters.exposure;
  renderer.setClearColor(0x000000, 1);

  const gpuName = readGPUName(gl);
  $("#gpu-label").textContent =
    gpuName.length > 28
      ? `${gpuName.slice(0, 28)}…`
      : gpuName;

  console.info("GARGANTUA GPU:", gpuName);
  console.info("Three.js revision:", THREE.REVISION);
}

function createScene() {
  scene = new THREE.Scene();

  /*
    全屏顶点着色器直接写 gl_Position，
    正交相机仅用于 Three.js RenderPass 接口。
  */
  screenCamera = new THREE.OrthographicCamera(
    -1,
    1,
    1,
    -1,
    0,
    1
  );

  virtualCamera = new THREE.PerspectiveCamera(
    parameters.fov,
    innerWidth / Math.max(innerHeight, 1),
    0.01,
    1000
  );

  virtualCamera.position.fromArray(views[0].position);

  orbit = new OrbitControls(virtualCamera, canvas);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.055;
  orbit.enablePan = false;
  orbit.minDistance = 5;
  orbit.maxDistance = 34;
  orbit.target.fromArray(views[0].target);
  orbit.update();

  orbit.addEventListener("start", () => {
    cinema = false;
    transition = null;
    updateCinemaLabel();
  });

  rayMaterial = new THREE.ShaderMaterial({
    vertexShader: rayVertexShader,
    fragmentShader: rayFragmentShader,
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
    uniforms: {
      uResolution: {
        value: new THREE.Vector2(1, 1)
      },
      uTime: {
        value: 0
      },
      uCameraPosition: {
        value: new THREE.Vector3()
      },
      uCameraRight: {
        value: new THREE.Vector3(1, 0, 0)
      },
      uCameraUp: {
        value: new THREE.Vector3(0, 1, 0)
      },
      uCameraForward: {
        value: new THREE.Vector3(0, 0, -1)
      },
      uLens: {
        value: new THREE.Vector4()
      },
      uDisk: {
        value: new THREE.Vector4()
      },
      uEnvironment: {
        value: new THREE.Vector4()
      },
      uTrace: {
        value: new THREE.Vector4()
      },
      uExtra: {
        value: new THREE.Vector4()
      }
    }
  });

  const geometry = new THREE.PlaneGeometry(2, 2);
  const quad = new THREE.Mesh(geometry, rayMaterial);

  quad.frustumCulled = false;
  scene.add(quad);
}

function createPostProcessing() {
  if (disablePost) {
    composer = null;
    return;
  }

  composer = new EffectComposer(renderer);

  composer.addPass(
    new RenderPass(scene, screenCamera)
  );

  bloomPass = new UnrealBloomPass(
    new THREE.Vector2(1, 1),
    parameters.bloomStrength,
    parameters.bloomRadius,
    parameters.bloomThreshold
  );

  composer.addPass(bloomPass);

  postPass = new ShaderPass(postShader);
  composer.addPass(postPass);

  composer.addPass(new OutputPass());
}

function checkShaderCompilation() {
  renderer.compile(scene, screenCamera);

  const programs = renderer.info.programs || [];

  if (programs.length === 0) {
    throw new Error(
      "Three.js 没有生成任何 WebGL Shader Program。"
    );
  }

  /*
    Three.js 通常会把编译日志打印到控制台。
    再执行一帧并检查 gl.getError，避免错误页误报。
  */
  renderer.render(scene, screenCamera);

  const code = gl.getError();

  if (code !== gl.NO_ERROR) {
    throw new Error(
      `Shader 初始渲染返回 WebGL 错误码：${code}`
    );
  }
}

function effectiveSteps() {
  const profile = qualityProfiles[quality];

  return Math.min(
    MAX_SHADER_STEPS,
    parameters.traceSteps,
    profile.maxSteps
  );
}

function applyParameters() {
  if (!rayMaterial || !renderer) {
    return;
  }

  rayMaterial.uniforms.uLens.value.set(
    parameters.mass,
    parameters.diskInner,
    Math.max(
      parameters.diskOuter,
      parameters.diskInner + 1
    ),
    parameters.diskThickness
  );

  rayMaterial.uniforms.uDisk.value.set(
    parameters.diskTemperature,
    parameters.diskBrightness,
    parameters.turbulence,
    parameters.rotation
  );

  rayMaterial.uniforms.uEnvironment.value.set(
    parameters.stars,
    parameters.galaxy,
    1,
    parameters.fov
  );

  rayMaterial.uniforms.uTrace.value.set(
    effectiveSteps(),
    parameters.stepScale,
    58,
    debugMode
  );

  renderer.toneMappingExposure = parameters.exposure;

  if (bloomPass) {
    bloomPass.strength = parameters.bloomStrength;
    bloomPass.radius = parameters.bloomRadius;
    bloomPass.threshold = parameters.bloomThreshold;
  }

  if (postPass) {
    postPass.uniforms.uVignette.value = parameters.vignette;
    postPass.uniforms.uGrain.value = parameters.grain;
    postPass.uniforms.uChromatic.value = parameters.chromatic;
  }

  virtualCamera.fov = parameters.fov;
  virtualCamera.updateProjectionMatrix();

  $("#quality-label").textContent = quality.toUpperCase();
  $("#debug-label").textContent = debugNames[debugMode];
}

function resize() {
  if (!renderer || !rayMaterial) {
    return;
  }

  const profile = qualityProfiles[quality];
  const mobileFactor = innerWidth < 760 ? 0.76 : 1;
  const scale = profile.scale * mobileFactor;

  const cssWidth = Math.max(2, innerWidth);
  const cssHeight = Math.max(2, innerHeight);

  const internalWidth = Math.max(
    2,
    Math.floor(cssWidth * scale)
  );

  const internalHeight = Math.max(
    2,
    Math.floor(cssHeight * scale)
  );

  const pixelRatio = Math.min(
    devicePixelRatio || 1,
    profile.maxPixelRatio
  );

  /*
    setSize 使用内部尺寸，CSS 尺寸单独设置。
    Composer 不再重复乘两次设备像素比。
  */
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(
    internalWidth,
    internalHeight,
    false
  );

  canvas.style.width = `${cssWidth}px`;
  canvas.style.height = `${cssHeight}px`;

  if (composer) {
    composer.setPixelRatio(pixelRatio);
    composer.setSize(
      internalWidth,
      internalHeight
    );
  }

  const drawingBuffer = new THREE.Vector2();
  renderer.getDrawingBufferSize(drawingBuffer);

  rayMaterial.uniforms.uResolution.value.copy(drawingBuffer);

  if (postPass) {
    postPass.uniforms.uResolution.value.copy(drawingBuffer);
  }

  virtualCamera.aspect =
    cssWidth / Math.max(cssHeight, 1);

  virtualCamera.updateProjectionMatrix();
}

function renderFrame() {
  if (composer) {
    composer.render();
  } else {
    renderer.render(scene, screenCamera);
  }
}

function setQuality(name, notify = true) {
  if (!qualityProfiles[name]) {
    throw new Error(`未知质量档：${name}`);
  }

  quality = name;

  $("#quality-button").textContent = name.toUpperCase();
  $("#quality-label").textContent = name.toUpperCase();

  applyParameters();
  resize();
  saveState();

  if (notify) {
    toast(`${name.toUpperCase()} QUALITY`);
  }
}

function cycleQuality() {
  const names = Object.keys(qualityProfiles);
  const index = names.indexOf(quality);
  setQuality(names[(index + 1) % names.length]);
}

function setDebugMode(mode) {
  debugMode = THREE.MathUtils.clamp(
    Math.round(mode),
    0,
    9
  );

  const banner = $("#debug-label-banner");

  banner.textContent =
    `DEBUG ${debugMode}: ${debugNames[debugMode]}`;

  banner.classList.toggle(
    "visible",
    debugMode !== 0
  );

  applyParameters();
  saveState();
}

function setView(index, immediate = false) {
  currentView = THREE.MathUtils.clamp(
    Math.round(index),
    0,
    views.length - 1
  );

  const view = views[currentView];

  $$("#presets button").forEach((button, buttonIndex) => {
    button.classList.toggle(
      "active",
      buttonIndex === currentView
    );
  });

  $("#view-label").textContent = view.name;

  const destinationPosition =
    new THREE.Vector3().fromArray(view.position);

  const destinationTarget =
    new THREE.Vector3().fromArray(view.target);

  if (immediate) {
    virtualCamera.position.copy(destinationPosition);
    orbit.target.copy(destinationTarget);
    orbit.update();
  } else {
    transition = {
      start: performance.now(),
      duration: 1300,
      fromPosition: virtualCamera.position.clone(),
      toPosition: destinationPosition,
      fromTarget: orbit.target.clone(),
      toTarget: destinationTarget
    };
  }

  cinema = false;
  updateCinemaLabel();
  saveState();
}

function updateTransition(now) {
  if (!transition) {
    return;
  }

  const raw = Math.min(
    1,
    (now - transition.start) / transition.duration
  );

  const t = raw * raw * (3 - 2 * raw);

  virtualCamera.position.lerpVectors(
    transition.fromPosition,
    transition.toPosition,
    t
  );

  orbit.target.lerpVectors(
    transition.fromTarget,
    transition.toTarget,
    t
  );

  if (raw >= 1) {
    transition = null;
  }
}

function updateCinema(time) {
  if (!cinema) {
    return;
  }

  const phase = time * parameters.cinemaSpeed;
  const radius = 13.3 + Math.sin(phase * 0.41) * 2.4;
  const elevation =
    2.1 +
    Math.sin(phase * 0.67) * 3.4 +
    Math.sin(phase * 0.19) * 1.2;

  virtualCamera.position.set(
    Math.cos(phase) * radius,
    elevation,
    Math.sin(phase) * radius
  );

  orbit.target.set(
    Math.sin(phase * 0.31) * 0.28,
    Math.sin(phase * 0.23) * 0.18,
    Math.cos(phase * 0.37) * 0.28
  );
}

function updateCameraUniforms() {
  virtualCamera.updateMatrixWorld();

  const elements = virtualCamera.matrixWorld.elements;

  rayMaterial.uniforms.uCameraRight.value
    .set(elements[0], elements[1], elements[2])
    .normalize();

  rayMaterial.uniforms.uCameraUp.value
    .set(elements[4], elements[5], elements[6])
    .normalize();

  rayMaterial.uniforms.uCameraForward.value
    .set(-elements[8], -elements[9], -elements[10])
    .normalize();

  rayMaterial.uniforms.uCameraPosition.value.copy(
    virtualCamera.position
  );
}

function updateCinemaLabel() {
  $("#cinema-label").classList.toggle(
    "visible",
    cinema
  );
}

function toggleCinema() {
  cinema = !cinema;
  transition = null;
  updateCinemaLabel();

  toast(
    cinema
      ? "CINEMATIC AUTOPILOT ON"
      : "CINEMATIC AUTOPILOT OFF"
  );
}

function togglePanel(force) {
  panelOpen = force ?? !panelOpen;
  panel.classList.toggle("open", panelOpen);
}

async function toggleMusic() {
  try {
    if (ambient.paused) {
      ambient.volume = 0.32;
      await ambient.play();
      $("#music-button").textContent = "MUSIC ON";
      toast("AMBIENT AUDIO ON");
    } else {
      ambient.pause();
      $("#music-button").textContent = "MUSIC OFF";
      toast("AMBIENT AUDIO OFF");
    }
  } catch (error) {
    console.warn("音频播放失败：", error);
    toast("BROWSER BLOCKED AUDIO");
  }
}

function captureFrame({
  download = true,
  filename = `gargantua-${Date.now()}.png`
} = {}) {
  renderFrame();

  const dataURL = canvas.toDataURL("image/png");

  if (download) {
    const link = document.createElement("a");
    link.href = dataURL;
    link.download = filename;
    link.click();
    toast("FRAME CAPTURED");
  }

  return dataURL;
}

function resetState() {
  localStorage.removeItem(STORAGE_KEY);

  parameters = { ...defaults };
  quality = safeMode ? "Standard" : "High";
  debugMode = 0;

  syncControls();
  setQuality(quality, false);
  setDebugMode(0);
  setView(0, true);

  cinema = !safeMode;
  updateCinemaLabel();

  toast("DEFAULT STATE RESTORED");
}

function restoreCamera() {
  try {
    const state = JSON.parse(
      localStorage.getItem(STORAGE_KEY)
    );

    if (
      Array.isArray(state?.camera) &&
      state.camera.length === 3 &&
      state.camera.every(Number.isFinite) &&
      Array.isArray(state?.target) &&
      state.target.length === 3 &&
      state.target.every(Number.isFinite)
    ) {
      virtualCamera.position.fromArray(state.camera);
      orbit.target.fromArray(state.target);
      orbit.update();

      cinema = false;
      updateCinemaLabel();
      return true;
    }
  } catch {
    // 默认相机足够安全。
  }

  return false;
}

function setupContextRecovery() {
  canvas.addEventListener(
    "webglcontextlost",
    (event) => {
      event.preventDefault();

      contextLost = true;
      running = false;

      if (animationFrame) {
        cancelAnimationFrame(animationFrame);
      }

      $("#status-label").textContent = "CONTEXT LOST";
      setLoading("GPU CONTEXT LOST — WAITING FOR RECOVERY");
    },
    false
  );

  canvas.addEventListener(
    "webglcontextrestored",
    () => {
      /*
        Three.js 的后处理目标和 Shader Program 都依赖原上下文。
        完整重建比尝试局部复用更可靠。
      */
      location.reload();
    },
    false
  );
}

function setupEvents() {
  addEventListener("resize", resize);

  $("#retry-button").addEventListener(
    "click",
    () => location.reload()
  );

  $("#copy-error-button").addEventListener(
    "click",
    async () => {
      const text = [
        fatalTitle.textContent,
        fatalMessage.textContent,
        fatalDetails.textContent
      ].join("\n\n");

      try {
        await navigator.clipboard.writeText(text);
        toast("ERROR COPIED");
      } catch {
        console.error(text);
        toast("COPY FAILED — SEE CONSOLE");
      }
    }
  );

  $("#safe-mode-button").addEventListener(
    "click",
    () => {
      const safeURL = new URL(location.href);
      safeURL.searchParams.set("safe", "1");
      safeURL.searchParams.set("post", "0");
      location.href = safeURL.href;
    }
  );

  $("#panel-button").addEventListener(
    "click",
    () => togglePanel()
  );

  $("#panel-close").addEventListener(
    "click",
    () => togglePanel(false)
  );

  $("#quality-button").addEventListener(
    "click",
    cycleQuality
  );

  $("#music-button").addEventListener(
    "click",
    toggleMusic
  );

  $("#reset-button").addEventListener(
    "click",
    resetState
  );

  $("#save-button").addEventListener(
    "click",
    () => saveState(true)
  );

  $$("#presets button").forEach((button, index) => {
    button.addEventListener(
      "click",
      () => setView(index)
    );
  });

  addEventListener("keydown", (event) => {
    if (
      event.target instanceof HTMLInputElement ||
      event.target instanceof HTMLTextAreaElement
    ) {
      return;
    }

    /*
      1–4 始终用于视角。
      Alt+0–9 用于调试，避免原版本按键冲突。
    */
    if (
      event.altKey &&
      /^[0-9]$/.test(event.key)
    ) {
      event.preventDefault();
      setDebugMode(Number(event.key));
      return;
    }

    if (/^[1-4]$/.test(event.key)) {
      setView(Number(event.key) - 1);
      return;
    }

    switch (event.key.toLowerCase()) {
      case " ":
        event.preventDefault();
        toggleCinema();
        break;

      case "q":
        cycleQuality();
        break;

      case "p":
        togglePanel();
        break;

      case "m":
        toggleMusic();
        break;

      case "h":
        hudVisible = !hudVisible;
        $("#hud").classList.toggle(
          "hidden",
          !hudVisible
        );
        break;

      case "s":
        captureFrame();
        break;

      case "r":
        resetState();
        break;
    }
  });

  addEventListener("beforeunload", () => {
    saveState();
  });

  addEventListener("error", (event) => {
    console.error("全局脚本错误：", event.error || event.message);
  });

  addEventListener("unhandledrejection", (event) => {
    console.error("未处理 Promise 错误：", event.reason);
  });
}

let fpsFrames = 0;
let fpsStart = performance.now();

function updateFPS(now) {
  fpsFrames += 1;

  if (now - fpsStart < 650) {
    return;
  }

  const fps = Math.round(
    fpsFrames * 1000 / Math.max(now - fpsStart, 1)
  );

  $("#fps-label").textContent = `${fps} FPS`;

  fpsFrames = 0;
  fpsStart = now;
}

function animate(now) {
  if (!running || contextLost) {
    return;
  }

  animationFrame = requestAnimationFrame(animate);

  const elapsed = clock.getElapsedTime();

  updateTransition(now);
  updateCinema(elapsed);

  orbit.enabled = !cinema && !transition;
  orbit.update();

  updateCameraUniforms();

  rayMaterial.uniforms.uTime.value = elapsed;

  if (postPass) {
    postPass.uniforms.uTime.value = elapsed;
  }

  renderFrame();
  updateFPS(now);
}

function selfTest() {
  const report = {
    timestamp: new Date().toISOString(),
    threeRevision: THREE.REVISION,
    webgl2: gl instanceof WebGL2RenderingContext,
    drawingBufferWidth: gl?.drawingBufferWidth || 0,
    drawingBufferHeight: gl?.drawingBufferHeight || 0,
    shaderPrograms: renderer?.info.programs?.length || 0,
    postProcessing: Boolean(composer),
    quality,
    safeMode,
    glError: null,
    passed: false
  };

  try {
    renderFrame();

    const code = gl.getError();
    report.glError = code;
    report.passed =
      report.webgl2 &&
      report.drawingBufferWidth > 0 &&
      report.drawingBufferHeight > 0 &&
      report.shaderPrograms > 0 &&
      code === gl.NO_ERROR;
  } catch (error) {
    report.error = normalizeError(error);
  }

  window.__GARGANTUA_TEST_RESULTS__ = report;
  console.info("GARGANTUA self-test:", report);

  return report;
}

function installPublicAPI() {
  window.gargantua = {
    capture: captureFrame,
    selfTest,
    setQuality,
    setView,
    setDebugMode,

    getParameters() {
      return { ...parameters };
    },

    setParameter(name, value) {
      if (!(name in parameters)) {
        throw new Error(`未知参数：${name}`);
      }

      const numericValue = Number(value);

      if (!Number.isFinite(numericValue)) {
        throw new Error(`参数不是有效数字：${value}`);
      }

      parameters[name] = numericValue;
      syncControls();
      applyParameters();
    }
  };
}

async function start() {
  hideFatal();
  setLoading("READING PERSISTED STATE");

  try {
    loadState();
    createControls();
    setupEvents();

    setLoading("CREATING WEBGL 2 CONTEXT");
    createRenderer();
    setupContextRecovery();

    setLoading("CREATING FULLSCREEN RAYTRACER");
    createScene();

    setLoading("BUILDING HDR POST PIPELINE");
    createPostProcessing();

    clock = new THREE.Clock();

    applyParameters();
    setQuality(quality, false);

    const restored = restoreCamera();

    if (!restored) {
      setView(0, true);
      cinema = !safeMode;
    }

    updateCinemaLabel();
    resize();
    updateCameraUniforms();

    setLoading("COMPILING SCHWARZSCHILD SHADER");
    checkShaderCompilation();

    setLoading("VALIDATING FIRST FRAME");
    renderFrame();

    const firstError = gl.getError();

    if (firstError !== gl.NO_ERROR) {
      throw new Error(
        `首帧 WebGL 错误码：${firstError}`
      );
    }

    installPublicAPI();

    const report = selfTest();

    if (!report.passed) {
      throw new Error(
        `启动自检失败：${JSON.stringify(report)}`
      );
    }

    $("#status-label").textContent = "NOMINAL";

    hideLoading();

    running = true;
    window.__GARGANTUA_READY__ = true;

    animate(performance.now());

    if (query.has("selftest")) {
      toast("SELF TEST PASSED");
    }

    if (query.has("capture")) {
      const delay = Math.max(
        200,
        Number(query.get("delay")) || 1800
      );

      setTimeout(() => {
        captureFrame({
          download: query.get("download") !== "0",
          filename:
            query.get("filename") ||
            "gargantua-capture.png"
        });
      }, delay);
    }
  } catch (error) {
    console.error("GARGANTUA 启动失败：", error);

    let title = "APPLICATION INITIALIZATION FAILURE";

    const message = String(error?.message || error);

    if (
      message.includes("WebGL") ||
      message.includes("webgl")
    ) {
      title = "WEBGL INITIALIZATION FAILURE";
    } else if (
      message.includes("Shader") ||
      message.includes("shader")
    ) {
      title = "SHADER COMPILATION FAILURE";
    } else if (
      message.includes("module") ||
      message.includes("import")
    ) {
      title = "MODULE LOADING FAILURE";
    }

    showFatal(
      title,
      error,
      [
        "建议排查顺序：",
        "1. 强制刷新 Ctrl/Cmd + Shift + R",
        "2. 确认通过 http://localhost 访问",
        "3. 查看 Console 中的第一条红色错误",
        "4. 点击 SAFE MODE 禁用后处理",
        "5. 确认 vendor 与 shaders.js 文件存在"
      ].join("\n")
    );
  }
}

start();
'''

REQUIRED_EXISTING_FILES = [
    "js/shaders.js",
    "vendor/three.module.js",
    "vendor/addons/controls/OrbitControls.js",
    "vendor/addons/postprocessing/EffectComposer.js",
    "vendor/addons/postprocessing/RenderPass.js",
    "vendor/addons/postprocessing/ShaderPass.js",
    "vendor/addons/postprocessing/UnrealBloomPass.js",
    "vendor/addons/postprocessing/OutputPass.js"
]

REWRITTEN_FILES = {
    "index.html": INDEX_HTML,
    "styles.css": STYLES_CSS,
    "js/main.js": MAIN_JS
}


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def verify_project():
    if not ROOT.exists():
        fail(
            f"找不到 {ROOT.resolve()}。\n"
            "请把本脚本放在 gargantua 文件夹的上一级运行。"
        )

    missing = []

    for relative in REQUIRED_EXISTING_FILES:
        path = ROOT / relative

        if not path.exists() or path.stat().st_size == 0:
            missing.append(relative)

    if missing:
        fail(
            "原项目缺少以下文件：\n  - " +
            "\n  - ".join(missing)
        )


def backup_files():
    BACKUP.mkdir(parents=True, exist_ok=True)

    for relative in REWRITTEN_FILES:
        source = ROOT / relative

        if not source.exists():
            continue

        destination = BACKUP / relative
        destination.parent.mkdir(parents=True, exist_ok=True)

        shutil.copy2(source, destination)
        print(f"[backup]  {source} -> {destination}")


def rewrite_files():
    for relative, content in REWRITTEN_FILES.items():
        destination = ROOT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)

        destination.write_text(
            textwrap.dedent(content).lstrip(),
            encoding="utf-8"
        )

        print(f"[rewrite] {destination}")


def verify_rewrite():
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    htmlmain = (ROOT / "js/main.js").read_text(encoding="utf-8")

    checks = {
        "显式 overlay 状态": "overlay--hidden" in index,
        "错误层默认隐藏": 'id="fatal" class="overlay overlay--hidden"' in index,
        "隐藏状态带 important": "display: none !important" in css,
        "主 Canvas 创建 WebGL2": 'canvas.getContext("webgl2"' in htmlmain,
        "真实 Shader 编译检查": "checkShaderCompilation" in htmlmain,
        "安全模式": 'query.get("safe")' in htmlmain,
        "后处理排查开关": 'query.get("post")' in htmlmain,
        "上下文恢复": "webglcontextrestored" in htmlmain,
        "截图接口": "captureFrame" in htmlmain,
        "公开测试接口": "__GARGANTUA_TEST_RESULTS__" in htmlmain,
        "21 项参数": len(parameterdefinitions_from_source(htmlmain)) == 21
    }

    failures = [
        name
        for name, passed in checks.items()
        if not passed
    ]

    if failures:
        fail(
            "V2 写入后的完整性检查失败：\n  - " +
            "\n  - ".join(failures)
        )

    print(f"[verify] 通过 {len(checks)} 项完整性检查")


def parameterdefinitions_from_source(source):
    start = source.find("const parameterDefinitions = [")
    end = source.find("];", start)

    if start < 0 or end < 0:
        return []

    block = source[start:end]
    return [
        line
        for line in block.splitlines()
        if line.strip().startswith('["')
    ]


def main():
    print("GARGANTUA V2 — APPLICATION LAYER REWRITE")
    print(f"Project: {ROOT.resolve()}\n")

    verify_project()
    backup_files()
    rewrite_files()
    verify_rewrite()

    print("\n重写完成。")
    print("\n启动：")
    print("  cd gargantua")
    print("  python -m http.server 8080")
    print("\n正常模式：")
    print("  http://localhost:8080/")
    print("\nGPU 自检：")
    print("  http://localhost:8080/?selftest=1")
    print("\n安全模式：")
    print("  http://localhost:8080/?safe=1&post=0")
    print("\n如果需要恢复旧版本：")
    print("  使用 gargantua/backup-v1/ 中的文件覆盖回来。")


if __name__ == "__main__":
    main()