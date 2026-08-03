#!/usr/bin/env python3
"""
GARGANTUA — Schwarzschild Black Hole Raytracer
Project generator.

Usage:
    python setup_gargantua.py
    cd gargantua
    python -m http.server 8080
    open http://localhost:8080

The generated project:
- Uses native HTML/CSS/JavaScript and ES modules.
- Uses a pinned, local copy of Three.js.
- Requires no bundler and no build step.
- Generates a local ambient WAV asset.
"""

from pathlib import Path
from urllib.request import urlopen, Request
import math
import struct
import wave
import textwrap
import sys

ROOT = Path("gargantua")
THREE_VERSION = "0.164.1"

FILES = {
    "index.html": r'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
  <meta name="theme-color" content="#020307">
  <meta name="description" content="Realtime Schwarzschild null-geodesic black hole raytracer">
  <title>GARGANTUA — Schwarzschild Black Hole Raytracer</title>
  <link rel="stylesheet" href="./styles.css">
  <link rel="preload" href="./assets/ambient.wav" as="audio" type="audio/wav">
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
  <canvas id="viewport" aria-label="Schwarzschild black hole raytracer"></canvas>

  <div id="loading">
    <div class="loader-ring"></div>
    <div class="loading-title">GARGANTUA</div>
    <div id="loading-detail">INITIALIZING SCHWARZSCHILD METRIC</div>
  </div>

  <div id="fatal" hidden>
    <h1>WEBGL INITIALIZATION FAILURE</h1>
    <p id="fatal-message"></p>
    <button onclick="location.reload()">RETRY</button>
  </div>

  <header id="topbar">
    <div class="brand">
      <strong>GARGANTUA</strong>
      <span>SCHWARZSCHILD NULL-GEODESIC RAYTRACER</span>
    </div>
    <div class="top-actions">
      <button id="quality-button" title="切换质量档 [Q]">HIGH</button>
      <button id="music-button" title="氛围音乐 [M]">MUSIC OFF</button>
      <button id="panel-button" title="参数面板 [P]">PARAMETERS</button>
    </div>
  </header>

  <aside id="panel" aria-label="Raytracer parameters">
    <div class="panel-head">
      <div>
        <strong>PHYSICAL / OPTICAL PARAMETERS</strong>
        <small>21 LIVE UNIFORMS</small>
      </div>
      <button id="panel-close" aria-label="关闭">×</button>
    </div>
    <div id="controls"></div>
    <div class="panel-footer">
      <button id="reset-button">RESET</button>
      <button id="save-button">SAVE STATE</button>
    </div>
  </aside>

  <nav id="presets" aria-label="Camera presets">
    <button data-view="0"><b>01</b><span>APPROACH</span></button>
    <button data-view="1"><b>02</b><span>EDGE</span></button>
    <button data-view="2"><b>03</b><span>POLAR</span></button>
    <button data-view="3"><b>04</b><span>PHOTON SPHERE</span></button>
  </nav>

  <section id="hud">
    <div class="reticle"></div>
    <div class="hud-left">
      <div><span>METRIC</span><b>SCHWARZSCHILD</b></div>
      <div><span>INTEGRATOR</span><b>SYMPLECTIC RK2</b></div>
      <div><span>FRAME</span><b id="fps">-- FPS</b></div>
      <div><span>QUALITY</span><b id="quality-label">HIGH</b></div>
    </div>
    <div class="hud-right">
      <div><span>VIEW</span><b id="view-label">APPROACH</b></div>
      <div><span>DEBUG</span><b id="debug-label">BEAUTY</b></div>
      <div><span>RAY STEPS</span><b id="steps-label">420</b></div>
      <div><span>STATUS</span><b id="status-label">NOMINAL</b></div>
    </div>
    <div class="hud-bottom">
      <span>DRAG ORBIT</span>
      <span>WHEEL ZOOM</span>
      <span>SPACE CINEMA</span>
      <span>0–9 DEBUG</span>
      <span>S SCREENSHOT</span>
      <span>H HUD</span>
    </div>
  </section>

  <div id="cinema-label">CINEMATIC AUTOPILOT</div>
  <div id="debug-banner"></div>
  <div id="toast"></div>

  <audio id="ambient" src="./assets/ambient.wav" preload="auto" loop></audio>

  <script type="module" src="./js/main.js"></script>
</body>
</html>
''',

    "styles.css": r''':root {
  color-scheme: dark;
  --ink: #edf4ff;
  --muted: #778292;
  --line: rgba(170, 205, 255, .19);
  --glass: rgba(3, 7, 13, .72);
  --accent: #ffd4a4;
}

* { box-sizing: border-box; }

html, body {
  width: 100%;
  height: 100%;
  margin: 0;
  overflow: hidden;
  background: #000;
  color: var(--ink);
  font-family: Inter, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

button, input { font: inherit; }

button {
  color: inherit;
  border: 1px solid var(--line);
  background: rgba(8, 13, 21, .7);
  cursor: pointer;
  letter-spacing: .08em;
  transition: border-color .2s, background .2s, color .2s;
}

button:hover {
  border-color: rgba(255, 220, 180, .65);
  background: rgba(30, 25, 23, .85);
  color: #fff3e5;
}

#viewport {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  touch-action: none;
  background: #000;
}

#loading, #fatal {
  position: fixed;
  z-index: 100;
  inset: 0;
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 16px;
  background: #010205;
  text-align: center;
}

#loading.hidden { display: none; }

.loader-ring {
  width: 46px;
  height: 46px;
  border: 1px solid rgba(255,255,255,.14);
  border-top-color: #ffd9ae;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.loading-title {
  margin-top: 12px;
  font-size: clamp(24px, 5vw, 52px);
  letter-spacing: .42em;
  padding-left: .42em;
}

#loading-detail {
  color: var(--muted);
  font-size: 10px;
  letter-spacing: .2em;
}

@keyframes spin { to { transform: rotate(360deg); } }

#fatal h1 {
  color: #ff958c;
  font-size: 20px;
  letter-spacing: .18em;
}

#fatal p {
  max-width: 620px;
  color: #aab2be;
  line-height: 1.7;
}

#fatal button { padding: 12px 24px; }

#topbar {
  position: fixed;
  z-index: 12;
  top: 0;
  left: 0;
  right: 0;
  min-height: 70px;
  padding: 18px 22px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  pointer-events: none;
  background: linear-gradient(to bottom, rgba(0,0,0,.58), transparent);
}

.brand {
  display: flex;
  flex-direction: column;
  gap: 4px;
  text-shadow: 0 2px 16px #000;
}

.brand strong {
  font-size: 17px;
  letter-spacing: .35em;
}

.brand span {
  color: #8490a0;
  font-size: 8px;
  letter-spacing: .17em;
}

.top-actions {
  display: flex;
  gap: 7px;
  pointer-events: auto;
}

.top-actions button {
  min-width: 85px;
  padding: 8px 10px;
  font-size: 9px;
  backdrop-filter: blur(12px);
}

#panel {
  position: fixed;
  z-index: 30;
  top: 0;
  right: 0;
  width: min(390px, 92vw);
  height: 100%;
  padding: 18px;
  overflow-y: auto;
  background: linear-gradient(135deg, rgba(8,12,19,.94), rgba(2,4,8,.9));
  border-left: 1px solid var(--line);
  box-shadow: -30px 0 90px rgba(0,0,0,.5);
  backdrop-filter: blur(22px);
  transform: translateX(102%);
  transition: transform .32s ease;
}

#panel.open { transform: translateX(0); }

.panel-head {
  position: sticky;
  z-index: 2;
  top: -18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -18px -18px 16px;
  padding: 18px;
  background: rgba(4,8,13,.94);
  border-bottom: 1px solid var(--line);
}

.panel-head strong {
  display: block;
  font-size: 10px;
  letter-spacing: .12em;
}

.panel-head small {
  display: block;
  margin-top: 5px;
  color: var(--muted);
  font-size: 8px;
  letter-spacing: .15em;
}

#panel-close {
  width: 32px;
  height: 32px;
  font-size: 18px;
}

.control {
  margin: 0 0 15px;
}

.control-head {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
  margin-bottom: 7px;
}

.control label {
  color: #aeb8c5;
  font-size: 9px;
  letter-spacing: .1em;
}

.control output {
  min-width: 64px;
  color: #ffe0ba;
  text-align: right;
  font-size: 9px;
}

.control input {
  width: 100%;
  height: 2px;
  appearance: none;
  background: #27303c;
  outline: none;
}

.control input::-webkit-slider-thumb {
  width: 12px;
  height: 12px;
  appearance: none;
  border-radius: 50%;
  background: #ffd4a4;
  box-shadow: 0 0 16px rgba(255,180,100,.7);
}

.control input::-moz-range-thumb {
  width: 12px;
  height: 12px;
  border: 0;
  border-radius: 50%;
  background: #ffd4a4;
}

.panel-footer {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding: 8px 0 20px;
}

.panel-footer button { padding: 11px; font-size: 9px; }

#presets {
  position: fixed;
  z-index: 12;
  left: 22px;
  bottom: 48px;
  display: grid;
  grid-template-columns: repeat(4, minmax(90px, 1fr));
  gap: 6px;
}

#presets button {
  min-width: 105px;
  padding: 9px 11px;
  text-align: left;
  backdrop-filter: blur(10px);
}

#presets b {
  display: block;
  color: #f2c897;
  font-size: 8px;
}

#presets span {
  display: block;
  margin-top: 4px;
  font-size: 8px;
}

#presets button.active {
  border-color: rgba(255,216,174,.75);
  background: rgba(66,43,28,.52);
}

#hud {
  position: fixed;
  z-index: 8;
  inset: 0;
  pointer-events: none;
  transition: opacity .25s;
}

#hud.hidden { opacity: 0; }

.reticle {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 24px;
  height: 24px;
  transform: translate(-50%, -50%);
  opacity: .32;
}

.reticle::before, .reticle::after {
  content: "";
  position: absolute;
  background: #d7e7f8;
}

.reticle::before {
  left: 0;
  top: 50%;
  width: 100%;
  height: 1px;
}

.reticle::after {
  left: 50%;
  top: 0;
  width: 1px;
  height: 100%;
}

.hud-left, .hud-right {
  position: absolute;
  top: 92px;
  display: grid;
  gap: 8px;
  font-size: 8px;
  letter-spacing: .1em;
  text-shadow: 0 2px 8px #000;
}

.hud-left { left: 22px; }
.hud-right { right: 22px; text-align: right; }

.hud-left div, .hud-right div {
  display: flex;
  gap: 10px;
}

.hud-right div { justify-content: flex-end; }

.hud-left span, .hud-right span { color: #647080; }
.hud-left b, .hud-right b { color: #cfdae6; font-weight: 500; }

.hud-bottom {
  position: absolute;
  left: 50%;
  bottom: 17px;
  display: flex;
  gap: 20px;
  transform: translateX(-50%);
  color: #6d7784;
  font-size: 7px;
  letter-spacing: .12em;
  white-space: nowrap;
}

#cinema-label, #debug-banner {
  position: fixed;
  z-index: 15;
  top: 88px;
  left: 50%;
  padding: 7px 10px;
  transform: translateX(-50%);
  color: #efcda8;
  border: 1px solid rgba(255,210,160,.25);
  background: rgba(0,0,0,.4);
  font-size: 8px;
  letter-spacing: .18em;
  opacity: 0;
  transition: opacity .25s;
  pointer-events: none;
}

#cinema-label.visible, #debug-banner.visible { opacity: 1; }
#debug-banner { top: 120px; color: #9bd8ff; }

#toast {
  position: fixed;
  z-index: 60;
  left: 50%;
  bottom: 90px;
  padding: 10px 15px;
  transform: translate(-50%, 12px);
  border: 1px solid var(--line);
  background: rgba(4,8,13,.86);
  color: #dce6f2;
  font-size: 9px;
  letter-spacing: .12em;
  opacity: 0;
  transition: .25s;
  pointer-events: none;
}

#toast.visible {
  opacity: 1;
  transform: translate(-50%, 0);
}

@media (max-width: 760px) {
  #topbar { padding: 14px; }
  .brand span { display: none; }
  .top-actions button { min-width: 0; padding: 8px; }
  #music-button { display: none; }

  #presets {
    left: 10px;
    right: 10px;
    bottom: 34px;
    grid-template-columns: repeat(4, 1fr);
  }

  #presets button {
    min-width: 0;
    padding: 8px 5px;
    text-align: center;
  }

  #presets span { font-size: 6px; }
  .hud-left, .hud-right { top: 75px; }
  .hud-left { left: 12px; }
  .hud-right { right: 12px; }
  .hud-bottom { display: none; }
  .reticle { display: none; }
}

@media (prefers-reduced-motion: reduce) {
  * { transition-duration: 0s !important; }
}
''',

    "js/shaders.js": r'''export const rayVertexShader = /* glsl */`
precision highp float;
varying vec2 vUv;

void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

export const rayFragmentShader = /* glsl */`
precision highp float;

#define MAX_STEPS 720
#define MAX_CROSSINGS 12
#define PI 3.141592653589793

varying vec2 vUv;

uniform vec2 uResolution;
uniform float uTime;
uniform vec3 uCameraPosition;
uniform vec3 uCameraRight;
uniform vec3 uCameraUp;
uniform vec3 uCameraForward;

uniform vec4 uLens;
uniform vec4 uDisk;
uniform vec4 uEnvironment;
uniform vec4 uTrace;
uniform vec4 uExtra;

float hash11(float p) {
  p = fract(p * 0.1031);
  p *= p + 33.33;
  p *= p + p;
  return fract(p);
}

float hash21(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);

  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0)), f.x),
    f.y
  );
}

float fbm(vec2 p) {
  float value = 0.0;
  float amplitude = 0.5;
  mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);

  for (int i = 0; i < 5; i++) {
    value += amplitude * noise2(p);
    p = rot * p * 2.03 + 13.7;
    amplitude *= 0.5;
  }

  return value;
}

vec3 blackbody(float kelvin) {
  float t = clamp((kelvin - 1000.0) / 11000.0, 0.0, 1.0);

  vec3 redHot = vec3(1.0, 0.055, 0.006);
  vec3 orange = vec3(1.0, 0.26, 0.035);
  vec3 whiteHot = vec3(1.0, 0.82, 0.56);
  vec3 blueWhite = vec3(0.68, 0.82, 1.0);

  vec3 c = mix(redHot, orange, smoothstep(0.0, 0.28, t));
  c = mix(c, whiteHot, smoothstep(0.22, 0.67, t));
  c = mix(c, blueWhite, smoothstep(0.68, 1.0, t));

  return c;
}

vec3 starField(vec3 d, float density) {
  d = normalize(d);

  vec2 sphere = vec2(
    atan(d.z, d.x) / (2.0 * PI),
    asin(clamp(d.y, -1.0, 1.0)) / PI
  );

  vec3 stars = vec3(0.0);

  for (int octave = 0; octave < 3; octave++) {
    float scale = mix(380.0, 1450.0, float(octave) / 2.0);
    vec2 grid = sphere * vec2(scale, scale * 0.52);
    vec2 id = floor(grid);
    vec2 f = fract(grid) - 0.5;
    float h = hash21(id + float(octave) * 71.7);
    float probability = mix(0.996, 0.985, density);
    float star = step(probability, h);
    float size = mix(0.065, 0.012, hash21(id + 19.1));
    float core = exp(-dot(f, f) / max(size * size, 0.00005));
    float flare = exp(-abs(f.x) * 70.0) * exp(-abs(f.y) * 9.0);
    flare += exp(-abs(f.y) * 70.0) * exp(-abs(f.x) * 9.0);
    vec3 tint = mix(
      vec3(1.0, 0.58, 0.28),
      vec3(0.55, 0.72, 1.0),
      hash21(id + 4.7)
    );
    stars += tint * star * (core * 7.0 + flare * core * 0.35);
  }

  return stars;
}

vec3 galaxyField(vec3 d, float amount) {
  vec3 axis = normalize(vec3(0.17, 0.91, 0.38));
  float latitude = abs(dot(normalize(d), axis));
  float band = exp(-latitude * 13.0);
  float coreBand = exp(-latitude * 42.0);

  vec2 p = vec2(
    atan(d.z, d.x) * 2.5,
    asin(clamp(d.y, -1.0, 1.0)) * 8.0
  );

  float dust = fbm(p * 1.4 + vec2(2.0, -uTime * 0.002));
  float knots = pow(fbm(p * 4.7), 3.0);
  float extinction = smoothstep(0.38, 0.76, fbm(p * 2.1 + 31.0));

  vec3 cool = vec3(0.10, 0.17, 0.31);
  vec3 warm = vec3(0.46, 0.25, 0.12);
  vec3 galaxy = mix(cool, warm, dust);
  galaxy *= band * (0.18 + 0.8 * dust);
  galaxy += vec3(0.55, 0.38, 0.25) * coreBand * knots * 1.8;
  galaxy *= mix(1.0, 0.18, extinction * band);

  return galaxy * amount;
}

vec3 diskEmission(
  vec3 hit,
  vec3 rayVelocity,
  float mass,
  out float dopplerOut,
  out float redshiftOut
) {
  float radius = length(hit.xz);
  float inner = uLens.y;
  float outer = uLens.z;

  float radialWindow =
    smoothstep(inner, inner + max(0.12, uLens.w), radius) *
    (1.0 - smoothstep(outer * 0.82, outer, radius));

  float phi = atan(hit.z, hit.x);
  float orbitalRate = uDisk.w / pow(max(radius, 1.0), 1.5);

  vec2 flow = vec2(
    phi * 3.2 - uTime * orbitalRate * 1.9,
    log(max(radius, 0.1)) * 7.0 + uTime * orbitalRate
  );

  float turbulence = fbm(flow * 1.35);
  float filaments = fbm(flow * vec2(3.8, 1.2) + turbulence * 3.0);
  float hotSpots = pow(max(0.0, filaments), 3.0);
  float structure = mix(0.72, 1.55, turbulence);
  structure += hotSpots * uDisk.z * 1.5;

  float radialHeat = pow(inner / max(radius, inner), 0.78);
  float edgeStress = 0.65 + 1.1 * exp(-abs(radius - inner * 1.18) * 1.4);

  vec3 tangent = normalize(vec3(-hit.z, 0.0, hit.x));
  float beta = clamp(sqrt(mass / max(radius - 2.0 * mass, 0.35)), 0.0, 0.78);
  vec3 velocity = tangent * beta;
  vec3 towardObserver = normalize(-rayVelocity);

  float gamma = inversesqrt(max(1.0 - beta * beta, 0.08));
  float doppler = 1.0 / max(gamma * (1.0 - dot(velocity, towardObserver)), 0.12);
  float gravitational = sqrt(max(1.0 - 2.0 * mass / radius, 0.015));
  float observedShift = clamp(doppler * gravitational, 0.12, 2.8);

  dopplerOut = doppler;
  redshiftOut = gravitational;

  float temperature = uDisk.x * radialHeat * observedShift;
  vec3 color = blackbody(temperature);

  float relativisticBeaming = pow(doppler, 3.0);
  float brightness =
    uDisk.y *
    radialWindow *
    radialHeat *
    edgeStress *
    structure *
    relativisticBeaming *
    gravitational;

  return color * brightness;
}

void main() {
  vec2 pixel = vUv * 2.0 - 1.0;
  float aspect = uResolution.x / max(uResolution.y, 1.0);
  float fovScale = tan(radians(uEnvironment.w) * 0.5);

  vec3 rayVelocity = normalize(
    uCameraForward +
    pixel.x * aspect * fovScale * uCameraRight +
    pixel.y * fovScale * uCameraUp
  );

  vec3 position = uCameraPosition;

  float mass = uLens.x;
  float schwarzschildRadius = 2.0 * mass;
  float photonSphere = 3.0 * mass;

  vec3 angularMomentum = cross(position, rayVelocity);
  float angularMomentumSquared = dot(angularMomentum, angularMomentum);

  vec3 accumulated = vec3(0.0);
  float transmittance = 1.0;
  float previousY = position.y;
  float minimumRadius = length(position);
  float nearPhotonPath = 0.0;
  float pathLength = 0.0;
  float lastDoppler = 1.0;
  float lastRedshift = 1.0;
  int crossings = 0;
  bool captured = false;
  bool escaped = false;
  float usedSteps = 0.0;

  for (int stepIndex = 0; stepIndex < MAX_STEPS; stepIndex++) {
    if (float(stepIndex) >= uTrace.x) break;

    usedSteps = float(stepIndex);
    float radius = length(position);
    minimumRadius = min(minimumRadius, radius);

    if (radius <= schwarzschildRadius * 1.003) {
      captured = true;
      break;
    }

    if (
      radius > uTrace.z &&
      dot(position, rayVelocity) > 0.0 &&
      stepIndex > 4
    ) {
      escaped = true;
      break;
    }

    float adaptiveStep = uTrace.y * clamp(radius * 0.032, 0.012, 0.34);
    adaptiveStep *= mix(0.72, 1.0, smoothstep(photonSphere, 8.0 * mass, radius));

    float inverseR5 = 1.0 / max(pow(radius, 5.0), 0.00001);
    vec3 acceleration =
      -3.0 * mass * angularMomentumSquared * position * inverseR5;

    rayVelocity += 0.5 * acceleration * adaptiveStep;
    vec3 nextPosition = position + rayVelocity * adaptiveStep;

    float nextRadius = length(nextPosition);
    vec3 nextAcceleration =
      -3.0 * mass * angularMomentumSquared * nextPosition /
      max(pow(nextRadius, 5.0), 0.00001);

    rayVelocity += 0.5 * nextAcceleration * adaptiveStep;

    float nextY = nextPosition.y;

    if (previousY * nextY <= 0.0 && crossings < MAX_CROSSINGS) {
      float denominator = previousY - nextY;
      float interpolation = abs(denominator) > 0.000001
        ? previousY / denominator
        : 0.5;

      vec3 hit = mix(position, nextPosition, clamp(interpolation, 0.0, 1.0));
      float diskRadius = length(hit.xz);

      if (diskRadius >= uLens.y && diskRadius <= uLens.z) {
        float doppler;
        float redshift;
        vec3 emission = diskEmission(
          hit,
          rayVelocity,
          mass,
          doppler,
          redshift
        );

        float grazing = 1.0 / max(abs(normalize(rayVelocity).y), 0.065);
        float opacity = clamp(
          uLens.w * grazing * (0.55 + 0.45 * fbm(hit.xz * 1.7)),
          0.035,
          0.82
        );

        accumulated += transmittance * emission * opacity;
        transmittance *= 1.0 - opacity * 0.72;
        lastDoppler = doppler;
        lastRedshift = redshift;
        crossings++;
      }
    }

    nearPhotonPath +=
      exp(-abs(nextRadius - photonSphere) / max(0.12 * mass, 0.01)) *
      adaptiveStep;

    pathLength += adaptiveStep;
    position = nextPosition;
    previousY = nextY;

    if (transmittance < 0.008) break;
  }

  vec3 background = vec3(0.0);

  if (escaped) {
    vec3 escapeDirection = normalize(rayVelocity);
    background += starField(escapeDirection, uEnvironment.x);
    background += galaxyField(escapeDirection, uEnvironment.y);
  }

  float criticalGlow = 1.0 - exp(-nearPhotonPath * 0.038);
  vec3 photonGlow = vec3(1.0, 0.26, 0.055) *
    criticalGlow * criticalGlow * 0.24;

  vec3 color = accumulated + transmittance * background;
  color += photonGlow * min(float(crossings), 2.0);

  int debugMode = int(uTrace.w + 0.5);

  if (debugMode == 1) {
    color = mix(
      vec3(0.01, 0.02, 0.05),
      vec3(1.0, 0.08, 0.01),
      usedSteps / max(uTrace.x, 1.0)
    );
  } else if (debugMode == 2) {
    color = captured ? vec3(1.0) : vec3(0.0);
  } else if (debugMode == 3) {
    float c = float(crossings) / 8.0;
    color = vec3(c, c * c * 0.5, 1.0 - c);
  } else if (debugMode == 4) {
    color = vec3(
      1.0 - lastRedshift,
      lastRedshift * 0.4,
      lastRedshift
    );
  } else if (debugMode == 5) {
    color = vec3(
      max(lastDoppler - 1.0, 0.0),
      0.1,
      max(1.0 - lastDoppler, 0.0)
    );
  } else if (debugMode == 6) {
    float r = clamp(
      (minimumRadius - schwarzschildRadius) /
      max(8.0 * mass, 0.01),
      0.0,
      1.0
    );
    color = vec3(1.0 - r, r, 0.15);
  } else if (debugMode == 7) {
    color = escaped
      ? starField(normalize(rayVelocity), uEnvironment.x) +
        galaxyField(normalize(rayVelocity), uEnvironment.y)
      : vec3(0.0);
  } else if (debugMode == 8) {
    color = accumulated;
  } else if (debugMode == 9) {
    color = normalize(rayVelocity) * 0.5 + 0.5;
  }

  if (captured && debugMode == 0) {
    color *= 0.0;
  }

  color *= uEnvironment.z;
  gl_FragColor = vec4(max(color, 0.0), 1.0);
}
`;

export const postShader = {
  uniforms: {
    tDiffuse: { value: null },
    uResolution: { value: null },
    uTime: { value: 0 },
    uVignette: { value: 0.42 },
    uGrain: { value: 0.055 },
    uChromatic: { value: 0.0012 }
  },

  vertexShader: /* glsl */`
    varying vec2 vUv;

    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,

  fragmentShader: /* glsl */`
    precision highp float;

    varying vec2 vUv;
    uniform sampler2D tDiffuse;
    uniform vec2 uResolution;
    uniform float uTime;
    uniform float uVignette;
    uniform float uGrain;
    uniform float uChromatic;

    float hash(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    void main() {
      vec2 centered = vUv - 0.5;
      float radius = length(centered);
      vec2 direction = radius > 0.0001 ? centered / radius : vec2(0.0);
      vec2 offset = direction * uChromatic * (0.2 + radius * radius * 2.4);

      vec3 color;
      color.r = texture2D(tDiffuse, vUv + offset).r;
      color.g = texture2D(tDiffuse, vUv).g;
      color.b = texture2D(tDiffuse, vUv - offset).b;

      float vignette = smoothstep(0.83, 0.18, radius);
      color *= mix(1.0, vignette, uVignette);

      float grain = hash(
        gl_FragCoord.xy + vec2(fract(uTime) * 173.17, uTime * 37.0)
      ) - 0.5;

      float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
      color += grain * uGrain * mix(1.0, 0.35, clamp(luminance, 0.0, 1.0));

      gl_FragColor = vec4(max(color, 0.0), 1.0);
    }
  `
};
''',

    "js/main.js": r'''import * as THREE from "three";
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
const fatalMessage = $("#fatal-message");
const panel = $("#panel");
const controlsRoot = $("#controls");
const toastElement = $("#toast");
const ambient = $("#ambient");

const STORAGE_KEY = "gargantua-state-v1";

const defaultParameters = {
  mass: 1.00,
  fov: 43,
  diskInner: 5.8,
  diskOuter: 18.0,
  diskThickness: 0.20,
  diskTemperature: 10500,
  diskBrightness: 3.4,
  turbulence: 0.82,
  rotation: 1.0,
  stars: 0.72,
  galaxy: 0.78,
  traceSteps: 420,
  stepScale: 1.0,
  bloomStrength: 1.15,
  bloomRadius: 0.52,
  bloomThreshold: 0.72,
  exposure: 1.0,
  vignette: 0.46,
  grain: 0.045,
  chromatic: 0.0012,
  cinemaSpeed: 0.16
};

const parameterDefinitions = [
  ["mass", "BLACK HOLE MASS M", 0.6, 1.8, 0.01, 2],
  ["fov", "CAMERA FIELD OF VIEW", 25, 75, 1, 0],
  ["diskInner", "DISK INNER RADIUS", 3.2, 9.0, 0.1, 1],
  ["diskOuter", "DISK OUTER RADIUS", 10, 30, 0.5, 1],
  ["diskThickness", "DISK OPTICAL THICKNESS", 0.03, 0.55, 0.01, 2],
  ["diskTemperature", "INNER DISK TEMPERATURE K", 3000, 18000, 100, 0],
  ["diskBrightness", "DISK EMISSION", 0.4, 7.0, 0.1, 1],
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
    scale: 0.66,
    pixelRatio: 1.25,
    steps: 250
  },
  High: {
    scale: 0.84,
    pixelRatio: 1.75,
    steps: 420
  },
  Cinematic: {
    scale: 1.0,
    pixelRatio: 2.0,
    steps: 700
  }
};

const debugNames = [
  "BEAUTY",
  "STEP HEATMAP",
  "EVENT HORIZON MASK",
  "DISK CROSSING COUNT",
  "GRAVITATIONAL REDSHIFT",
  "DOPPLER FACTOR",
  "MINIMUM RADIUS",
  "LENSED STAR FIELD",
  "DISK EMISSION ONLY",
  "RAY DIRECTION"
];

const viewPresets = [
  {
    name: "APPROACH",
    position: [0.4, 5.1, 15.8],
    target: [0, 0.25, 0]
  },
  {
    name: "EDGE",
    position: [13.5, 0.85, 4.0],
    target: [0, 0.1, 0]
  },
  {
    name: "POLAR",
    position: [0.5, 16.5, 2.2],
    target: [0, 0, 0]
  },
  {
    name: "PHOTON SPHERE",
    position: [7.9, 2.0, 7.4],
    target: [0, 0, 0]
  }
];

let parameters = { ...defaultParameters };
let quality = "High";
let debugMode = 0;
let currentView = 0;
let cinema = true;
let hudVisible = true;
let panelVisible = false;
let contextLost = false;
let toastTimer = 0;

let renderer;
let composer;
let bloomPass;
let postPass;
let scene;
let screenCamera;
let virtualCamera;
let orbit;
let rayMaterial;
let clock;

function showFatal(message) {
  loading.classList.add("hidden");
  fatal.hidden = false;
  fatalMessage.textContent = message;
}

function toast(message) {
  toastElement.textContent = message;
  toastElement.classList.add("visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(
    () => toastElement.classList.remove("visible"),
    1800
  );
}

function loadState() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (!stored) return;

    if (stored.parameters) {
      parameters = {
        ...defaultParameters,
        ...stored.parameters
      };
    }

    if (qualityProfiles[stored.quality]) {
      quality = stored.quality;
    }

    if (Number.isInteger(stored.debugMode)) {
      debugMode = Math.max(0, Math.min(9, stored.debugMode));
    }
  } catch (error) {
    console.warn("Stored state ignored:", error);
  }
}

function saveState(silent = false) {
  const state = {
    parameters,
    quality,
    debugMode,
    camera: virtualCamera ? virtualCamera.position.toArray() : null,
    target: orbit ? orbit.target.toArray() : null
  };

  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  if (!silent) toast("STATE SAVED");
}

function formatValue(key, value, precision) {
  if (key === "diskTemperature") return `${Math.round(value)} K`;
  if (key === "traceSteps") return `${Math.round(value)}`;
  if (key === "fov") return `${Math.round(value)}°`;
  return Number(value).toFixed(precision);
}

function createParameterUI() {
  controlsRoot.innerHTML = "";

  for (const definition of parameterDefinitions) {
    const [key, label, min, max, step, precision] = definition;
    const wrapper = document.createElement("div");
    wrapper.className = "control";

    const head = document.createElement("div");
    head.className = "control-head";

    const labelElement = document.createElement("label");
    labelElement.htmlFor = `parameter-${key}`;
    labelElement.textContent = label;

    const output = document.createElement("output");
    output.textContent = formatValue(key, parameters[key], precision);

    const input = document.createElement("input");
    input.id = `parameter-${key}`;
    input.type = "range";
    input.min = min;
    input.max = max;
    input.step = step;
    input.value = parameters[key];

    input.addEventListener("input", () => {
      parameters[key] = Number(input.value);
      output.textContent = formatValue(key, parameters[key], precision);
      updateUniforms();
      saveState(true);
    });

    head.append(labelElement, output);
    wrapper.append(head, input);
    controlsRoot.append(wrapper);
  }
}

function syncParameterUI() {
  for (const [key, , , , , precision] of parameterDefinitions) {
    const input = $(`#parameter-${key}`);
    if (!input) continue;
    input.value = parameters[key];
    input.parentElement.querySelector("output").textContent =
      formatValue(key, parameters[key], precision);
  }
}

function restoreCameraState() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (
      Array.isArray(stored?.camera) &&
      stored.camera.length === 3 &&
      Array.isArray(stored?.target)
    ) {
      virtualCamera.position.fromArray(stored.camera);
      orbit.target.fromArray(stored.target);
      orbit.update();
      cinema = false;
      $("#cinema-label").classList.remove("visible");
      return true;
    }
  } catch (_) {}

  return false;
}

function initRenderer() {
  if (!window.WebGLRenderingContext) {
    throw new Error("此浏览器未提供 WebGL。请启用硬件加速或使用现代浏览器。");
  }

  renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: false,
    alpha: false,
    powerPreference: "high-performance",
    preserveDrawingBuffer: true
  });

  if (!renderer.capabilities.isWebGL2) {
    console.warn("WebGL 2 unavailable; running compatibility path.");
  }

  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = parameters.exposure;
  renderer.setClearColor(0x000000, 1);

  canvas.addEventListener("webglcontextlost", (event) => {
    event.preventDefault();
    contextLost = true;
    $("#status-label").textContent = "CONTEXT LOST";
    loadingDetail.textContent = "GPU CONTEXT LOST — WAITING FOR RECOVERY";
    loading.classList.remove("hidden");
  });

  canvas.addEventListener("webglcontextrestored", () => {
    $("#status-label").textContent = "RECOVERING";
    location.reload();
  });
}

function initScene() {
  scene = new THREE.Scene();
  screenCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  virtualCamera = new THREE.PerspectiveCamera(
    parameters.fov,
    innerWidth / innerHeight,
    0.01,
    1000
  );

  virtualCamera.position.fromArray(viewPresets[0].position);

  orbit = new OrbitControls(virtualCamera, canvas);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.055;
  orbit.enablePan = false;
  orbit.minDistance = 5.0;
  orbit.maxDistance = 34.0;
  orbit.target.fromArray(viewPresets[0].target);
  orbit.update();

  orbit.addEventListener("start", () => {
    cinema = false;
    $("#cinema-label").classList.remove("visible");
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

  const quad = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2),
    rayMaterial
  );

  quad.frustumCulled = false;
  scene.add(quad);

  composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, screenCamera));

  bloomPass = new UnrealBloomPass(
    new THREE.Vector2(innerWidth, innerHeight),
    parameters.bloomStrength,
    parameters.bloomRadius,
    parameters.bloomThreshold
  );

  composer.addPass(bloomPass);

  postPass = new ShaderPass(postShader);
  composer.addPass(postPass);
  composer.addPass(new OutputPass());

  clock = new THREE.Clock();
}

function updateUniforms() {
  if (!rayMaterial) return;

  const profile = qualityProfiles[quality];
  const effectiveSteps = Math.min(
    MAX_SHADER_STEPS,
    Math.min(parameters.traceSteps, profile.steps)
  );

  rayMaterial.uniforms.uLens.value.set(
    parameters.mass,
    parameters.diskInner,
    Math.max(parameters.diskOuter, parameters.diskInner + 1),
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
    1.0,
    parameters.fov
  );

  rayMaterial.uniforms.uTrace.value.set(
    effectiveSteps,
    parameters.stepScale,
    58.0,
    debugMode
  );

  renderer.toneMappingExposure = parameters.exposure;

  bloomPass.strength = parameters.bloomStrength;
  bloomPass.radius = parameters.bloomRadius;
  bloomPass.threshold = parameters.bloomThreshold;

  postPass.uniforms.uVignette.value = parameters.vignette;
  postPass.uniforms.uGrain.value = parameters.grain;
  postPass.uniforms.uChromatic.value = parameters.chromatic;

  $("#steps-label").textContent = `${Math.round(effectiveSteps)}`;
  $("#debug-label").textContent = debugNames[debugMode];
}

const MAX_SHADER_STEPS = 720;

function resize() {
  if (!renderer || !composer) return;

  const profile = qualityProfiles[quality];
  const mobileReduction = innerWidth < 760 ? 0.78 : 1.0;
  const renderScale = profile.scale * mobileReduction;
  const pixelRatio = Math.min(
    devicePixelRatio || 1,
    profile.pixelRatio
  );

  const width = Math.max(2, Math.floor(innerWidth * renderScale));
  const height = Math.max(2, Math.floor(innerHeight * renderScale));

  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(width, height, false);

  canvas.style.width = `${innerWidth}px`;
  canvas.style.height = `${innerHeight}px`;

  composer.setPixelRatio(pixelRatio);
  composer.setSize(width, height);

  rayMaterial.uniforms.uResolution.value.set(
    width * pixelRatio,
    height * pixelRatio
  );

  postPass.uniforms.uResolution.value.set(
    width * pixelRatio,
    height * pixelRatio
  );

  virtualCamera.aspect = innerWidth / Math.max(innerHeight, 1);
  virtualCamera.updateProjectionMatrix();
}

function setQuality(name) {
  quality = name;
  $("#quality-button").textContent = name.toUpperCase();
  $("#quality-label").textContent = name.toUpperCase();
  updateUniforms();
  resize();
  saveState(true);
  toast(`${name.toUpperCase()} QUALITY`);
}

function cycleQuality() {
  const names = Object.keys(qualityProfiles);
  const next = names[(names.indexOf(quality) + 1) % names.length];
  setQuality(next);
}

function setDebugMode(mode) {
  debugMode = Math.max(0, Math.min(9, mode));
  $("#debug-label").textContent = debugNames[debugMode];

  const banner = $("#debug-banner");
  banner.textContent = `DEBUG ${debugMode}: ${debugNames[debugMode]}`;
  banner.classList.toggle("visible", debugMode !== 0);

  updateUniforms();
  saveState(true);
}

function setView(index, immediate = false) {
  currentView = Math.max(0, Math.min(viewPresets.length - 1, index));
  const preset = viewPresets[currentView];

  $$("#presets button").forEach((button, buttonIndex) => {
    button.classList.toggle("active", buttonIndex === currentView);
  });

  $("#view-label").textContent = preset.name;

  if (immediate) {
    virtualCamera.position.fromArray(preset.position);
    orbit.target.fromArray(preset.target);
    orbit.update();
  } else {
    cameraTransition = {
      start: performance.now(),
      duration: 1500,
      fromPosition: virtualCamera.position.clone(),
      toPosition: new THREE.Vector3().fromArray(preset.position),
      fromTarget: orbit.target.clone(),
      toTarget: new THREE.Vector3().fromArray(preset.target)
    };
  }

  cinema = false;
  $("#cinema-label").classList.remove("visible");
  saveState(true);
}

let cameraTransition = null;

function smoothStep(t) {
  return t * t * (3 - 2 * t);
}

function updateCameraTransition(now) {
  if (!cameraTransition) return;

  const t = Math.min(
    1,
    (now - cameraTransition.start) / cameraTransition.duration
  );

  const eased = smoothStep(t);

  virtualCamera.position.lerpVectors(
    cameraTransition.fromPosition,
    cameraTransition.toPosition,
    eased
  );

  orbit.target.lerpVectors(
    cameraTransition.fromTarget,
    cameraTransition.toTarget,
    eased
  );

  if (t >= 1) {
    cameraTransition = null;
  }
}

function toggleCinema() {
  cinema = !cinema;
  cameraTransition = null;
  $("#cinema-label").classList.toggle("visible", cinema);
  toast(cinema ? "CINEMATIC AUTOPILOT ON" : "CINEMATIC AUTOPILOT OFF");
}

function updateCinema(time) {
  if (!cinema) return;

  const speed = parameters.cinemaSpeed;
  const phase = time * speed;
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
  const right = rayMaterial.uniforms.uCameraRight.value;
  const up = rayMaterial.uniforms.uCameraUp.value;
  const forward = rayMaterial.uniforms.uCameraForward.value;

  right.set(elements[0], elements[1], elements[2]).normalize();
  up.set(elements[4], elements[5], elements[6]).normalize();
  forward.set(-elements[8], -elements[9], -elements[10]).normalize();

  rayMaterial.uniforms.uCameraPosition.value.copy(
    virtualCamera.position
  );
}

function togglePanel(force) {
  panelVisible = force ?? !panelVisible;
  panel.classList.toggle("open", panelVisible);
}

async function toggleMusic() {
  try {
    if (ambient.paused) {
      ambient.volume = 0;
      await ambient.play();

      let volume = 0;
      const fade = setInterval(() => {
        volume += 0.025;
        ambient.volume = Math.min(0.38, volume);
        if (volume >= 0.38) clearInterval(fade);
      }, 35);

      $("#music-button").textContent = "MUSIC ON";
      toast("AMBIENT AUDIO ON");
    } else {
      ambient.pause();
      $("#music-button").textContent = "MUSIC OFF";
      toast("AMBIENT AUDIO OFF");
    }
  } catch (error) {
    console.warn("Audio playback blocked:", error);
    toast("AUDIO REQUIRES USER GESTURE");
  }
}

function captureFrame(options = {}) {
  const {
    download = true,
    filename = `gargantua-${Date.now()}.png`
  } = options;

  composer.render();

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

function resetAll() {
  parameters = { ...defaultParameters };
  quality = "High";
  debugMode = 0;
  syncParameterUI();
  setQuality(quality);
  setDebugMode(0);
  setView(0, true);
  cinema = true;
  $("#cinema-label").classList.add("visible");
  localStorage.removeItem(STORAGE_KEY);
  toast("DEFAULT STATE RESTORED");
}

function setupEvents() {
  addEventListener("resize", resize);

  $("#panel-button").addEventListener("click", () => togglePanel());
  $("#panel-close").addEventListener("click", () => togglePanel(false));
  $("#quality-button").addEventListener("click", cycleQuality);
  $("#music-button").addEventListener("click", toggleMusic);
  $("#reset-button").addEventListener("click", resetAll);
  $("#save-button").addEventListener("click", () => saveState(false));

  $$("#presets button").forEach((button, index) => {
    button.addEventListener("click", () => setView(index));
  });

  addEventListener("keydown", (event) => {
    if (
      event.target instanceof HTMLInputElement ||
      event.target instanceof HTMLTextAreaElement
    ) return;

    if (/^[0-9]$/.test(event.key)) {
      setDebugMode(Number(event.key));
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
      case "m":
        toggleMusic();
        break;
      case "p":
        togglePanel();
        break;
      case "h":
        hudVisible = !hudVisible;
        $("#hud").classList.toggle("hidden", !hudVisible);
        break;
      case "s":
        captureFrame();
        break;
      case "r":
        resetAll();
        break;
      case "1":
      case "2":
      case "3":
      case "4":
        setView(Number(event.key) - 1);
        break;
    }
  });

  addEventListener("beforeunload", () => saveState(true));
}

let fpsFrames = 0;
let fpsStart = performance.now();

function updateFPS(now) {
  fpsFrames++;

  if (now - fpsStart >= 600) {
    const fps = Math.round(
      fpsFrames * 1000 / Math.max(now - fpsStart, 1)
    );

    $("#fps").textContent = `${fps} FPS`;
    fpsFrames = 0;
    fpsStart = now;
  }
}

function render(now) {
  requestAnimationFrame(render);

  if (contextLost) return;

  const elapsed = clock.getElapsedTime();

  updateCameraTransition(now);
  updateCinema(elapsed);

  orbit.enabled = !cinema && !cameraTransition;
  orbit.update();

  updateCameraUniforms();

  rayMaterial.uniforms.uTime.value = elapsed;
  postPass.uniforms.uTime.value = elapsed;

  composer.render();
  updateFPS(now);
}

function runSelfTest() {
  const report = {
    timestamp: new Date().toISOString(),
    webgl: Boolean(renderer.getContext()),
    webgl2: renderer.capabilities.isWebGL2,
    shaderPrograms: 0,
    canvasWidth: canvas.width,
    canvasHeight: canvas.height,
    finiteCamera: virtualCamera.position
      .toArray()
      .every(Number.isFinite),
    errors: []
  };

  try {
    renderer.compile(scene, screenCamera);
    report.shaderPrograms = renderer.info.programs?.length ?? 0;
    composer.render();

    const gl = renderer.getContext();
    const error = gl.getError();

    if (error !== gl.NO_ERROR) {
      report.errors.push(`WebGL error code: ${error}`);
    }
  } catch (error) {
    report.errors.push(String(error?.stack || error));
  }

  report.passed =
    report.webgl &&
    report.canvasWidth > 0 &&
    report.canvasHeight > 0 &&
    report.finiteCamera &&
    report.errors.length === 0;

  window.__GARGANTUA_TEST_RESULTS__ = report;
  console.info("GARGANTUA self-test:", report);

  if (new URLSearchParams(location.search).has("selftest")) {
    toast(report.passed ? "SELF TEST PASSED" : "SELF TEST FAILED");
  }

  return report;
}

async function start() {
  loadState();
  createParameterUI();

  try {
    loadingDetail.textContent = "CREATING WEBGL RENDER PIPELINE";
    initRenderer();

    loadingDetail.textContent = "COMPILING NULL-GEODESIC INTEGRATOR";
    initScene();

    setupEvents();
    updateUniforms();
    setQuality(quality);
    setDebugMode(debugMode);

    const restored = restoreCameraState();

    if (!restored) {
      setView(0, true);
      cinema = true;
    }

    $("#cinema-label").classList.toggle("visible", cinema);
    resize();

    await new Promise((resolve) =>
      requestAnimationFrame(() =>
        requestAnimationFrame(resolve)
      )
    );

    updateCameraUniforms();
    composer.render();

    const testReport = runSelfTest();

    if (!testReport.passed) {
      console.warn("Startup diagnostics reported warnings:", testReport);
      $("#status-label").textContent = "DEGRADED";
    } else {
      $("#status-label").textContent = "NOMINAL";
    }

    loading.classList.add("hidden");
    render(performance.now());

    window.__GARGANTUA_READY__ = true;
    window.gargantua = {
      capture: captureFrame,
      setDebugMode,
      setView,
      setQuality,
      getParameters: () => ({ ...parameters }),
      setParameter(name, value) {
        if (!(name in parameters)) {
          throw new Error(`Unknown parameter: ${name}`);
        }

        parameters[name] = Number(value);
        syncParameterUI();
        updateUniforms();
      },
      selfTest: runSelfTest
    };

    const query = new URLSearchParams(location.search);

    if (query.has("capture")) {
      const delay = Math.max(
        100,
        Number(query.get("delay")) || 1800
      );

      setTimeout(() => {
        captureFrame({
          download: query.get("download") !== "0",
          filename: query.get("filename") || "gargantua-capture.png"
        });
      }, delay);
    }
  } catch (error) {
    console.error(error);
    showFatal(
      `${error.message || error}. 请确认通过 HTTP 静态服务器访问，而不是直接打开 file:// URL。`
    );
  }
}

start();
''',

    "README.md": r'''# GARGANTUA — Schwarzschild Black Hole Raytracer

全屏实时 Schwarzschild 黑洞零测地线光线追踪实验。

## 物理与图形实现

主体画面由 Fragment Shader 对每个像素独立积分光线轨迹：

\[
u'' + u = 3 M u^2
\]

其笛卡尔等价轨迹形式使用中心加速度：

\[
\frac{d^2 \mathbf{r}}{d\lambda^2}
=
-\frac{3 M L^2}{r^5}\mathbf{r}
\]

其中：

- `M`：黑洞质量参数
- `L = |r × v|`：光线角动量
- `r = 2M`：Schwarzschild 事件视界
- `r = 3M`：光子球
- 积分器：二阶对称 kick-drift-kick / symplectic RK2
- 近黑洞区域自动减小步长
- 每条光线最多记录 12 次吸积盘平面穿越

未使用黑球、圆环几何、黑洞贴图、视频或预渲染图像。

## 视觉特性

- Schwarzschild 零测地线积分
- 事件视界捕获判定
- 光子球临界轨迹
- 多重吸积盘像
- 引力透镜星空与银河
- 程序化星空
- 程序化银河尘埃带
- 开普勒盘面速度
- 相对论 Doppler 增亮
- 引力红移
- 程序化盘面湍流
- HDR Unreal Bloom
- ACES Filmic Tone Mapping
- 暗角
- 胶片颗粒
- 轻微色散

## 启动

项目无需构建。必须使用 HTTP 服务器，不要直接双击 HTML。

```bash
cd gargantua
python -m http.server 8080
```

访问：

```text
http://localhost:8080
```

## 质量档

- Standard：低分辨率、最多约 250 步
- High：平衡档、最多约 420 步
- Cinematic：Retina 高质量、最多约 700 步

移动设备会额外降低内部渲染分辨率，但保留物理积分。

## 快捷键

- `Space`：电影镜头循环
- `1–4`：四个镜头预设
- `Q`：切换质量档
- `P`：参数面板
- `M`：音乐
- `H`：HUD
- `S`：截图
- `R`：恢复默认值
- `0–9`：调试视图

## 调试视图

- `0`：最终画面
- `1`：积分步数热图
- `2`：事件视界捕获遮罩
- `3`：吸积盘穿越次数
- `4`：引力红移
- `5`：Doppler 因子
- `6`：光线最小半径
- `7`：透镜星空
- `8`：吸积盘辐射
- `9`：最终光线方向

## URL 截图接口

自动下载：

```text
http://localhost:8080/?capture=1&delay=2500
```

不自动下载，仅供 Playwright/Puppeteer 读取：

```text
http://localhost:8080/?capture=1&download=0
```

自动化接口：

```javascript
await page.waitForFunction(() => window.__GARGANTUA_READY__);
const report = await page.evaluate(() => window.gargantua.selfTest());
const image = await page.evaluate(() =>
  window.gargantua.capture({ download: false })
);
```

设置参数：

```javascript
window.gargantua.setParameter("mass", 1.2);
window.gargantua.setQuality("Cinematic");
window.gargantua.setView(1);
window.gargantua.setDebugMode(0);
```

## 状态持久化

以下状态存储在 LocalStorage：

- 21 项参数
- 质量档
- 调试模式
- 相机位置
- OrbitControls 目标点

## WebGL 恢复

监听：

- `webglcontextlost`
- `webglcontextrestored`

上下文恢复后页面自动重建完整渲染管线。

## 测试

静态资源测试：

```bash
python smoke_test.py
```

浏览器测试：

```text
http://localhost:8080/?selftest=1
```

浏览器控制台：

```javascript
window.__GARGANTUA_TEST_RESULTS__
window.gargantua.selfTest()
```

注意：不同 GPU 的 WebGL 编译器、浮点精度和性能存在差异，因此最终帧率取决于设备。
''',

    "smoke_test.py": r'''#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(__file__).resolve().parent

required = [
    "index.html",
    "styles.css",
    "js/main.js",
    "js/shaders.js",
    "assets/ambient.wav",
    "vendor/three.module.js",
    "vendor/addons/controls/OrbitControls.js",
    "vendor/addons/postprocessing/EffectComposer.js",
    "vendor/addons/postprocessing/RenderPass.js",
    "vendor/addons/postprocessing/ShaderPass.js",
    "vendor/addons/postprocessing/UnrealBloomPass.js",
    "vendor/addons/postprocessing/OutputPass.js",
    "vendor/addons/postprocessing/Pass.js",
    "vendor/addons/shaders/CopyShader.js",
    "vendor/addons/shaders/LuminosityHighPassShader.js",
    "vendor/addons/shaders/OutputShader.js",
]

failures = []

for relative in required:
    path = root / relative
    if not path.exists():
        failures.append(f"Missing: {relative}")
    elif path.stat().st_size == 0:
        failures.append(f"Empty: {relative}")

index = (root / "index.html").read_text(encoding="utf-8")
main = (root / "js/main.js").read_text(encoding="utf-8")
shaders = (root / "js/shaders.js").read_text(encoding="utf-8")

checks = {
    "local Three.js import map": '"three": "./vendor/three.module.js"' in index,
    "no CDN runtime imports": "https://" not in index,
    "fragment geodesic loop": "#define MAX_STEPS 720" in shaders,
    "event horizon": "schwarzschildRadius" in shaders,
    "multiple disk crossings": "MAX_CROSSINGS" in shaders,
    "Doppler factor": "relativisticBeaming" in shaders,
    "gravitational redshift": "gravitational" in shaders,
    "procedural stars": "starField" in shaders,
    "procedural galaxy": "galaxyField" in shaders,
    "Bloom": "UnrealBloomPass" in main,
    "ACES": "ACESFilmicToneMapping" in main,
    "context recovery": "webglcontextrestored" in main,
    "capture API": "captureFrame" in main,
    "21 parameter definitions": main.count('["') >= 21,
}

for label, passed in checks.items():
    if not passed:
        failures.append(f"Failed check: {label}")

if failures:
    print("GARGANTUA STATIC SMOKE TEST: FAILED")
    for failure in failures:
        print(" -", failure)
    sys.exit(1)

print("GARGANTUA STATIC SMOKE TEST: PASSED")
print(f"Checked {len(required)} required files and {len(checks)} source invariants.")
print("Run browser GPU validation at: http://localhost:8080/?selftest=1")
''',

    "TEST_RESULTS.md": r'''# Test Results

## Static source and asset test

Command:

```bash
python smoke_test.py
```

Expected result after successful project generation:

```text
GARGANTUA STATIC SMOKE TEST: PASSED
Checked 16 required files and 14 source invariants.
Run browser GPU validation at: http://localhost:8080/?selftest=1
```

## Runtime WebGL test

URL:

```text
http://localhost:8080/?selftest=1
```

Runtime report is exposed as:

```javascript
window.__GARGANTUA_TEST_RESULTS__
```

The report checks:

- WebGL context creation
- Non-zero drawing buffer
- Camera finite-number state
- Shader program compilation
- Initial composer render
- `gl.getError() === gl.NO_ERROR`

## Validation status

The source includes automated static and browser-side diagnostics. Actual GPU
results must be collected on the target browser/device because WebGL shader
compilation, floating-point precision and driver behavior cannot be executed
inside the project-generation environment.
'''
}

VENDOR_URLS = {
    "vendor/three.module.js":
        f"https://unpkg.com/three@{THREE_VERSION}/build/three.module.js",

    "vendor/addons/controls/OrbitControls.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/controls/OrbitControls.js",

    "vendor/addons/postprocessing/Pass.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/Pass.js",

    "vendor/addons/postprocessing/EffectComposer.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/EffectComposer.js",

    "vendor/addons/postprocessing/RenderPass.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/RenderPass.js",

    "vendor/addons/postprocessing/ShaderPass.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/ShaderPass.js",

    "vendor/addons/postprocessing/UnrealBloomPass.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/UnrealBloomPass.js",

    "vendor/addons/postprocessing/OutputPass.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/postprocessing/OutputPass.js",

    "vendor/addons/shaders/CopyShader.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/shaders/CopyShader.js",

    "vendor/addons/shaders/LuminosityHighPassShader.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/shaders/LuminosityHighPassShader.js",

    "vendor/addons/shaders/OutputShader.js":
        f"https://unpkg.com/three@{THREE_VERSION}/examples/jsm/shaders/OutputShader.js",
}


def write_text_files():
    for relative, content in FILES.items():
        destination = ROOT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            textwrap.dedent(content).lstrip(),
            encoding="utf-8"
        )
        print(f"[write]    {destination}")


def download_file(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)

    request = Request(
        url,
        headers={
            "User-Agent": "GARGANTUA-project-generator/1.0"
        }
    )

    with urlopen(request, timeout=45) as response:
        data = response.read()

    if len(data) < 100:
        raise RuntimeError(f"Downloaded file is unexpectedly small: {url}")

    destination.write_bytes(data)
    print(f"[vendor]   {destination} ({len(data):,} bytes)")


def download_vendor():
    print(f"\nDownloading pinned Three.js r{THREE_VERSION} vendor files...")

    for relative, url in VENDOR_URLS.items():
        destination = ROOT / relative

        if destination.exists() and destination.stat().st_size > 100:
            print(f"[existing] {destination}")
            continue

        download_file(url, destination)


def generate_ambient_audio():
    destination = ROOT / "assets/ambient.wav"
    destination.parent.mkdir(parents=True, exist_ok=True)

    sample_rate = 22050
    duration = 16.0
    frame_count = int(sample_rate * duration)

    with wave.open(str(destination), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)

        frames = bytearray()

        for index in range(frame_count):
            t = index / sample_rate

            fade_in = min(1.0, t / 2.0)
            fade_out = min(1.0, (duration - t) / 2.0)
            envelope = max(0.0, min(fade_in, fade_out))

            slow = 0.74 + 0.26 * math.sin(2 * math.pi * 0.031 * t)
            pulse = 0.72 + 0.28 * math.sin(2 * math.pi * 0.083 * t)

            base = (
                math.sin(2 * math.pi * 36.0 * t) * 0.32 +
                math.sin(2 * math.pi * 54.0 * t + 0.8) * 0.18 +
                math.sin(2 * math.pi * 72.0 * t + 1.7) * 0.09 +
                math.sin(2 * math.pi * 108.0 * t + 0.4) * 0.04
            )

            shimmer = (
                math.sin(2 * math.pi * 181.0 * t + math.sin(t * 0.21)) *
                0.018
            )

            left = (base * slow + shimmer) * envelope * 0.48
            right = (
                base * pulse +
                math.sin(2 * math.pi * 179.0 * t + 1.2) * 0.018
            ) * envelope * 0.48

            left_sample = int(max(-1, min(1, left)) * 32767)
            right_sample = int(max(-1, min(1, right)) * 32767)

            frames.extend(struct.pack("<hh", left_sample, right_sample))

        wav.writeframes(frames)

    print(f"[audio]    {destination} ({destination.stat().st_size:,} bytes)")


def run_static_test():
    namespace = {
        "__file__": str(ROOT / "smoke_test.py"),
        "__name__": "__generated_smoke_test__"
    }

    source = (ROOT / "smoke_test.py").read_text(encoding="utf-8")

    try:
        exec(compile(source, str(ROOT / "smoke_test.py"), "exec"), namespace)
    except SystemExit as exit_error:
        if exit_error.code:
            raise RuntimeError("Generated project failed its static smoke test.")


def main():
    print("GARGANTUA — Schwarzschild Black Hole Raytracer")
    print(f"Generating project in: {ROOT.resolve()}\n")

    try:
        write_text_files()
        download_vendor()
        generate_ambient_audio()
        run_static_test()
    except Exception as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        print(
            "If vendor download failed, verify network access and run this "
            "script again. Existing source files will be preserved.",
            file=sys.stderr
        )
        sys.exit(1)

    print("\nProject generation complete.")
    print("\nStart server:")
    print(f"  cd {ROOT}")
    print("  python -m http.server 8080")
    print("\nOpen:")
    print("  http://localhost:8080")
    print("\nGPU self-test:")
    print("  http://localhost:8080/?selftest=1")
    print("\nAutomated screenshot:")
    print("  http://localhost:8080/?capture=1&delay=2500")


if __name__ == "__main__":
    main()