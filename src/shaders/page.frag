in vec2 v; out vec4 o; uniform sampler2D uTex; uniform float uVeil, uRain; uniform vec2 uFrom;
void main() {
  vec2 s = vec2(v.x, 1. - v.y) * uView, w = (s - uView * .5) / uCam.z + uCam.xy; vec4 t = texture(uTex, v); float k = max(uCam.z, .7);
  float day = t.r * (1. - t.b * .72), light = 0.;
  if (uDark > .001) { // night: the moon is thin; lamps, windows and packets light what is near them
    vec2 e = 1. / vec2(textureSize(uTex, 0)); for (int i = 0; i < 4; i++) { vec2 j = vec2(i & 1, i >> 1) - .5; light += pow(textureLod(uTex, v + j * e * 32., 5.).g, .62) * .30 + pow(textureLod(uTex, v + j * e * 72., 6.).g, .62) * .42 + pow(textureLod(uTex, v + j * e * 150., 7.).g, .62) * .40; }
    light = 1. - exp(-(light * .95 + textureLod(uTex, v, 3.).g * .6 + min(t.g, .34) * 2.1)); float r = max(t.r - .035, 0.), moon = .15 + .17 * smoothstep(.55, 1., t.r); float n = .030 + r * moon * (1. - t.b * .45) + r * light * .92 + smoothstep(.33, .8, t.g) * .95 + light * .035; float blank = .045 + (.968 - t.r) * .85 + t.g; day = mix(day, mix(blank, n, smoothstep(0., .6, t.a)), uDark);
  } else { float gl = textureLod(uTex, v, 3.).g; day += gl * .06; }
  float val = day, paper = mix(.968, .045, uDark);
  if (uRain > 0.) { vec2 q = s * vec2(1., .16) + vec2(s.y * .12, -uTime * 260.); float r = smoothstep(.80, .92, n2(q * .55)) * smoothstep(.4, .7, n1(s * .02 + uTime)); val = mix(val, mix(.45, .5, uDark), r * uRain * .28); }
  float r = length((s - uFrom) / uView.y), sp = fb(s * .16) * .42 + n1(s * .9) * .06, f = uVeil * 2.3 - r - sp, veil = smoothstep(0., .05, f), wet = exp(-max(f, 0.) * 22.) * veil * step(uVeil, .999); val = mix(val, paper, veil); val = mix(val, mix(.1, .9, uDark), wet * .5);
  { float c = clamp((val - .035) / .933, 0., 1.), s = c * c * (3. - 2. * c); val = .035 + .933 * mix(c, s, .55 * (1. - uDark)); }
  float tooth = (n1(w * k * .9) - .5) * .62 + (n2(w * k * 2.3) - .5) * .5, mid = 1. - abs(val * 2. - 1.); val += tooth * (.018 + .10 * mid * mid + .07 * mid); val += (fb(w * k * .06) - .5) * .02;   // pigment settles in the valleys of the paper
  vec2 c = v - .5; val = mix(val, paper, smoothstep(.42, .78, length(c * vec2(1., 1.05))) * .28);
  o = vec4(vec3(clamp(val, 0., 1.)), 1.);
}
