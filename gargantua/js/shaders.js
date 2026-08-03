export const rayVertexShader = /* glsl */`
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
