in vec3 vP; out vec4 o;                                    // o: brightness, glow, cast shadow, how far it is painted
uniform sampler2D uA, uB, uH, uSeen, uRip, uRef; uniform sampler2DArray uG; uniform vec4 uRing[8], uPick, uPond; uniform int uRings; uniform float uHigh, uMirror;
float band(float d, float w, float e) { return 1. - smoothstep(w - e, w + e, abs(d)); }
float H(vec2 p) { return texture(uH, p / SPAN).r; }
vec2 gx, gy;
/** one ground scan, laid twice at different turns so that it never seems to repeat. tone, slope x, slope y */
vec3 scan(float k, vec2 p, float s, float m) {
  vec3 a = textureGrad(uG, vec3(p * s, k), gx * s, gy * s).rgb; vec2 q = vec2(p.x * .8 + p.y * .6, p.y * .8 - p.x * .6) * s * .77 + .37; vec3 b = textureGrad(uG, vec3(q, k), gx * s * .77, gy * s * .77).rgb; return mix(a, b, m) - .5;
}
/** strokes that keep their size on the page at any zoom: two scales, one melting into the next */
float strokes(vec2 q, vec2 flow, float z) {
  float l = log2(clamp(z, .1, 3.) * 1.25), i = floor(l), f = smoothstep(.25, .75, l - i), r = 0.;
  for (int k = 0; k < 2; k++) { float s = exp2(i + float(k)); vec2 v = q * s, m = flow * s; float a = n1(vec2((v.x - m.x) * .034, (v.y - m.y) * .30 + n1(v * .013) * 9.)), b = n2(vec2((v.x + m.x * .7) * .061, (v.y + m.y * .7) * .55)); r += (a * .62 + b * .38) * (k == 0 ? 1. - f : f); }
  return r;
}
/** washes laid one over another, each drying with a dark rim. x: how much ink, y: the rims */
vec2 wash(vec2 p) {
  p += (vec2(fb(p * .9), fb(p * .9 + 50.)) - .5) * 1.6; float a = fb(p * .16 + 3.), b = fb(p * .085 + 61.); vec2 r = vec2(0.);
  for (int i = 0; i < 3; i++) { float t = .42 + .075 * float(i), v = i == 1 ? b : a, k = .5 + .5 * n1(p * .31 + float(i) * 9.); r.x += mix(smoothstep(t - .05, t + .09, v), smoothstep(t - .008, t + .02, v), k * k) * .34; r.y += smoothstep(t - .008, t + .002, v) * (1. - smoothstep(t + .002, t + .035, v)) * k * k; } return r;
}
void main() {
  vec2 p = vP.xy; float h = vP.z, z = uCam.z, px = 1. / (z * uDpr); gx = dFdx(p); gy = dFdy(p);
  vec2 w2 = vec2((p.x - p.y) * 64., (p.x + p.y) * 32.);    // flat world px, as a hand would draw on the page
  vec2 wob = vec2(fb(p * 9.) - .5, fb(p * 9. + 71.) - .5); float calm = texture(uA, p / SPAN).b; vec4 a = texture(uA, (p + wob * mix(.075, .012, calm)) / SPAN), b = texture(uB, (p + wob * .5) / SPAN);
  float wet = (a.r - .5) * 6., road = (.5 - a.g) * 4., aa = max(fwidth(wet), .012);
  float seen0 = texture(uSeen, p / SPAN).r, seen = smoothstep(.12, .42, seen0 + (fb(p * 5.) - .5) * .5 * (1. - seen0) + (n2(p * 30.) - .5) * .12 * (1. - seen0)), rim = seen * (1. - smoothstep(.42, .75, seen0));
  float d = 0., glow = 0., lit = 1., e = max(.32, px * 1.5); vec2 g = vec2(H(p + vec2(e, 0)) - H(p - vec2(e, 0)), H(p + vec2(0, e)) - H(p - vec2(0, e))) / (2. * e); float steep = length(g);
  vec3 sun = normalize(mix(vec3(-.6, .8, 1.1), vec3(.8, -.6, 1.1), uSun)); float mixer = smoothstep(.36, .64, fb(p * .9 + 40.)), fine = smoothstep(.12, .5, z);
  if (seen > .002) {
    // ---- what the ground is made of, from real scans
    float green = b.r, sand = b.g, rock = clamp(b.b + smoothstep(.75, 1.7, steep), 0., 1.), snow = b.a * (1. - smoothstep(1.1, 2.0, steep) * .8), pave = a.b, forest = smoothstep(.55, .9, green);
    vec3 t = scan(1., p, .42, mixer); vec2 ws = wash(p); float base = .045 + .15 * ws.x + .06 * ws.y, amp = .46; vec2 bump = t.yz * .8;
    if (green > .02) { vec3 q = mix(scan(0., p, .5, mixer), scan(7., p, .45, mixer), forest); float k = green; t = mix(t, q, k); base = mix(base, .05 + .21 * ws.x + .09 * ws.y + .30 * forest, k); amp = mix(amp, .60 + .1 * forest, k); bump = mix(bump, q.yz, k); }
    if (sand > .02) { vec3 q = scan(2., p, .4, mixer); t = mix(t, q, sand); float dune = sin((p.x * .9 + p.y * .4 + (fb(p * .5) - .5) * 9.) * 5.) * .5; base = mix(base, .045 + .05 * ws.x + .03 * ws.y + .028 * dune * fine, sand); amp = mix(amp, .22, sand); bump = mix(bump, q.yz * .5, sand); }
    if (rock > .02) { vec2 r = vec2((p.x - p.y) * .5, (p.x + p.y) * .5 - h * 1.1); vec3 q = scan(3., r, .34, mixer) * .75 + scan(3., r, .09, 1. - mixer) * .6; t = mix(t, q, rock); base = mix(base, .30 + .16 * ws.x, rock); amp = mix(amp, .8, rock); bump = mix(bump, q.yz * 1.5, rock); }
    if (snow > .02) { vec3 q = scan(4., p, .3, mixer); t = mix(t, q, snow); base = mix(base, .012 + .03 * ws.y, snow); amp = mix(amp, .07, snow); bump = mix(bump, q.yz * .35, snow); }
    float field = smoothstep(.45, .55, a.a); if (field > .01) { vec3 q = scan(6., p, .55, mixer); float row = sin(p.y * 25.1) * .5 + .5; t = mix(t, q, field); base = mix(base, .15 + .20 * row * fine + .10 * ws.x, field); amp = mix(amp, .25, field); }
    // roads: ruts in the earth between villages, setts in town
    float inroad = smoothstep(.05, -.07, road + wob.x * .14 * (1. - pave)), stone = max(inroad * smoothstep(.35, .65, pave), pave * smoothstep(.5, .75, pave) * .92); float line = 0.;
    if (inroad > .01) { vec3 q = scan(6., p, .6, mixer); float rut = band(road + .21, .05, .05); t = mix(t, q, inroad); base = mix(base, .045 + .13 * rut, inroad); amp = mix(amp, .26, inroad); bump = mix(bump, q.yz * .6, inroad); line += band(road + wob.x * .03, .022 + .4 * px * .02, .028) * (.45 + .5 * n1(p * 6.)) * (1. - stone); }
    if (stone > .01) { vec3 q = textureGrad(uG, vec3(p * .8, 5.), gx * .8, gy * .8).rgb - .5; t = mix(t, q, stone); base = mix(base, .055 + .15 * ws.x + .06 * ws.y - .05 * inroad, stone); amp = mix(amp, .80, stone); bump = mix(bump, q.yz * 1.2, stone); line += band(road, .03, .025) * .75 * step(-.5, road); }
    { float gr = length(vec2(dFdx(calm), dFdy(calm))) / max(length(vec2(length(gx), length(gy))) * .7071, 1e-5), kerb = band(calm - .5, .16, .10) * smoothstep(1.3, 2.1, gr) * (1. - inroad); base = mix(base, .03, kerb * .8); line += band(calm - .33, .05, .05) * smoothstep(1.3, 2.1, gr) * (1. - inroad) * .75; }   // a kerb of pale stone round every lawn
    // ---- light: the sun on slopes and on every pebble, and hills that shade the valley behind them
    vec3 N = normalize(vec3(-g + bump * (.55 + .45 * fine), 1.)); float lam = max(dot(N, sun), 0.) / sun.z; lit = clamp(.16 + .84 * lam, .06, 1.3); float cloud = smoothstep(.50, .60, fb(p * .021 - uGone * .012 + 11.)); lit *= 1. - .15 * cloud * (1. - uDark);
    if (uHigh > 1.2) { float sh = 0., j = n2(gl_FragCoord.xy) * .5 + .4; for (int i = 0; i < 9; i++) { float s = (float(i) + j) * .62 * (1. + float(i) * .22); vec2 q = p + sun.xy / sun.z * s; sh = max(sh, smoothstep(0., .5 + s * .1, H(q) - h - s)); } lit *= 1. - .62 * sh; }
    float dent = max(H(p + vec2(.9, .9)) + H(p - vec2(.9, .9)) + H(p + vec2(.9, -.9)) + H(p + vec2(-.9, .9)) - 4. * H(p), 0.); lit *= 1. - min(dent * .16, .3);
    d = clamp(base - t.x * amp, 0., 1.); d = 1. - (1. - d) * lit; d = d < 0. ? 0. : d;
    // short brush marks: grass standing on the page, cuts down a cliff, contour strokes on hills
    float tuft = n2(vec2(w2.x * 2.3 + w2.y * .25, w2.y * .52)); line += smoothstep(.76, .86, tuft) * (1. - rock) * (1. - sand) * (1. - snow) * (1. - inroad) * (1. - stone) * smoothstep(.5, .6, fb(p * 1.7 + 40.)) * .42 * smoothstep(.35, .8, z);
    float cut = n2(vec2((p.x - p.y) * 10., (p.x + p.y) * 2. - h * 5.5)) * .6 + n1(vec2((p.x - p.y) * 23., (p.x + p.y) * 3. - h * 9.)) * .4; line += smoothstep(.56, .72, cut) * smoothstep(.5, 1.5, steep) * .5 * mix(1., .4, snow);
    d = 1. - (1. - clamp(d, 0., 1.)) * (1. - clamp(line, 0., 1.) * .8);
    // ---- water
    float sea = smoothstep(-aa, aa, wet);
    if (sea > 0.) {
      float depth = smoothstep(0., 3., wet); vec2 q = w2; vec2 flow = vec2((uGone.x - uGone.y) * 18., (uGone.x + uGone.y) * 4.);      // how far the waves have come, in world px
      float wave = strokes(q, flow, z), s1 = wave, s2 = strokes(q.yx * vec2(.3, 1.) + 40., flow.yx * .3, z), swell = fb(vec2(p.x - p.y, (p.x + p.y) * 1.9) * .045 + uGone * .01); vec2 n = vec2(s1 - .5, s2 - .5) * (.4 + .6 * depth);
      vec2 r = (p - uPond.xy) / uPond.z; if (r.x > .01 && r.y > .01 && r.x < .99 && r.y < .99) { float k = 1. / 128., rh = texture(uRip, r).r; vec2 rn = vec2(texture(uRip, r + vec2(k, 0)).r - texture(uRip, r - vec2(k, 0)).r, texture(uRip, r + vec2(0, k)).r - texture(uRip, r - vec2(0, k)).r); n += vec2(rn.x - rn.y, rn.x + rn.y) * 7.; wave += clamp((rn.x * sun.x + rn.y * sun.y) * 16., -.35, .35); }
      vec2 uv = gl_FragCoord.xy / (uView * uDpr) + n * vec2(.010, .022) * min(z, 1.3) * uMirror; vec4 m = texture(uRef, uv); float up = min(h, 0.);
      float stroke = smoothstep(.52, .62, wave), glint = smoothstep(.60, .70, strokes(q + 310., flow * 1.3, z) + (.5 - swell) * .35), deepw = smoothstep(1.5, 3., wet), close = smoothstep(.1, .42, z); glint *= .3 + .7 * close; stroke *= .5 + .5 * close; float ink = .16 + .24 * depth + .22 * deepw * smoothstep(.36, .62, swell) + .17 * stroke * (.35 + .65 * depth) - .34 * glint * (.35 + .65 * depth);
      ink = mix(ink, 1. - m.r / max(m.a, .01), m.a * (.62 + .15 * uDark) * uMirror) + m.a * .12 * uMirror; glow += m.g * .55 * uMirror; ink = mix(d * .75 + .06, ink, smoothstep(-.1, .55, wet));
      float lap = wet - .16 - .11 * sin(uTime * .9 + fb(p * 1.3) * 11.); ink -= band(lap, .035, .04) * .42 * smoothstep(.3, .5, n1(p * 8. + uTime * .06)); ink += band(wet - .02, .04, .05) * .45 * (.4 + .9 * n1(p * 24.));
      d = mix(d, clamp(ink, 0., 1.), sea);
    }
  }
  // ---- land no one has reached: a pencil drawing on bare paper
  float pencil = (band(road, .03 + px, .03) * step(wet, 0.) + band(wet, .04 + px, .04)) * .13; float con = abs(fract(h * 1.25 + .5) - .5) / max(fwidth(h * 1.25), .001); pencil += (1. - smoothstep(.4, 1.4, con)) * step(.35, h) * .10; vec2 far = abs(fract(p / 8.) - .5); pencil += smoothstep(.5 - .0032 * max(px, 1.), .5, max(far.x, far.y)) * .05; pencil *= .6 + .7 * n1(p * 11.);
  d = mix(pencil, d, seen) + rim * .13 * (1. - step(0., wet) * .5);
  if (uPick.z > 0.) { vec2 k = abs(fract(p) - .5); float r = length(p - uPick.xy), m = smoothstep(.5 - .02 * px, .5, max(k.x, k.y)) * .55 * (1. - smoothstep(uPick.z * .3, uPick.z, r)); d = max(d, m); glow = max(glow, m * uDark * .5); }
  for (int i = 0; i < uRings; i++) {                       // a brush circle under a chosen thing
    vec4 c = uRing[i]; vec2 q = (w2 - c.xy) * vec2(1., 2.); float t = atan(q.y, q.x), r = length(q) + (n1(vec2(t * 9., c.x * .1)) - .5) * c.z * .05, turn = fract((t + 2.2) / 6.2832), body = c.z * .055 * (.45 + 1.1 * turn), dry = smoothstep(.25, .75, n2(vec2(r * .9, t * 5.)) + 1.1 - turn);
    float m = (1. - smoothstep(body * .7, body, abs(r - c.z))) * dry * step(turn, abs(c.w)); d = max(d, m * .9); glow = max(glow, m * uDark * .8);
  }
  o = vec4(mix(.968, .035, clamp(d, 0., 1.)), glow, 0., seen);
}
