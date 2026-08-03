#!/usr/bin/env python3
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
