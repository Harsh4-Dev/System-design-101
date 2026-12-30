in vec2 vUv; in vec2 vL; flat in vec4 vR, vS, vA, vB, vC; flat in vec2 vF; out vec4 o;
uniform sampler2DArray uP0, uP1, uP2, uP3, uP4; uniform float uFlip, uStage; uniform int uPass;
void main() {
  float lod = max(vS.y, 0.), in_ = exp2(lod) * .5 / 2048.; vec2 uv = clamp(vUv, vR.xy + in_, vR.zw - in_); float g = floor(vS.x / 16.), ready = vC.z; vec3 at = vec3(uv, vS.x - g * 16.); vec4 t; if (ready < .01) discard;
  if (g < .5) t = textureLod(uP0, at, lod); else if (g < 1.5) { t = textureLod(uP1, at, lod); } else if (g < 2.5) { t = textureLod(uP2, at, lod); } else if (g < 3.5) { t = textureLod(uP3, at, lod); } else { t = textureLod(uP4, at, lod); }
  float cover = t.a, line = clamp(1. - 2. * t.b, 0., 1.), glow = clamp(2. * t.b - 1., 0., 1.), wash = mix(t.r, t.g, vS.w > .5 ? 1. - uSun : uSun);
  float bloom = vA.x * ready, high = -vL.y / max(vS.z, 1.), n = fb(vL * .11 + vB.y * 37.);
  // nearness: solid things are as near as the edge of their footprint below this pixel
  float s = max(min(vF.x - vL.x / 64., vF.y + vL.x / 64.), 0.); if (vS.w > .5) s = max(min(vF.x + vL.x / 64., vF.y - vL.x / 64.), 0.); float z = (s * 32. - vL.y) / UP, near = z > 0. ? deep(vB.z + s, vB.w + z) : deep(vB.z + vL.y / 32., vB.w);
  gl_FragDepth = depthOf(near + (uPass == 1 ? .4 : .14));
  // painting in: lines run ahead, washes flood up from the ground after them
  float lines = smoothstep(0., .25, bloom * 1.9 - high * .7 - n * .5), flood = smoothstep(0., .22, bloom * 2.3 - .75 - high * .6 - (n - .3) * .9), front = flood * (1. - flood) * 4., faint = (1. - lines) * .13 * (1. - uStage);
  if (uPass == 1) { float k = wash * (1. - smoothstep(0., .5, cover)) * flood * (1. - vA.w) * (1. - vA.z * .7); if (k < .02) discard; o = uStage > .5 ? vec4(0., 0., 0., k * mix(.75, .5, uDark)) : vec4(0., 0., k, k); return; }
  if (uPass == 2 && cover < .5) discard;
  float al = max(cover * max(lines, faint), line * max(lines, faint * 1.4) * step(.01, cover)); if (al < .02 || uPass == 4 && al < .6 || uPass == 3 && al >= .6) discard;   // solid parts first, soft edges over them
  wash = mix(wash, wash * .22 + .18 * smoothstep(.46, .54, fract((vL.x + vL.y * 1.7) * .085 + n * .5)), vA.z); glow *= 1. - vA.z; float ghost = vA.w; wash *= flood * (1. - ghost * .8);
  float busy = vB.x, lamp = step(.88, glow), cell = n2(floor(vL / 3.) * 7.3 + floor(uTime * (1.5 + 7. * busy)) * 13.7 + vB.y * 50.); if (busy > 0.) glow *= mix(1., step(.42 - busy * .1, cell), lamp); glow *= flood * (1. - ghost);
  // work rises inside like ink in a glass, with a wet edge at the level
  float level = vA.y * 1.04, y = high + (n - .5) * .05, hot = smoothstep(.42, .72, vA.y), full = smoothstep(.03, -.03, y - level) * hot * cover, edge = exp(-pow((y - level) * 60. / (1. + vS.z * .004), 2.)) * hot * cover, over = smoothstep(.9, 1.1, vA.y);
  float ink = 1. - (1. - wash) * (1. - line * .85); ink = 1. - (1. - ink) * (1. - full * (.30 + .28 * over)) * (1. - edge * .22); ink = clamp(ink + front * .22 * cover, 0., 1.);
  float v = .968 * (1. - ink) + .035 * ink; al *= 1. - ghost * .35; float gl = glow * (.25 + .75 * uDark) + edge * uDark * .16 + ghost * line * uDark * .8;
  if (uStage > .5) { v = mix(v, .05 + v * .86, uDark); v = min(v + gl * .8, 1.); o = vec4(vec3(v) * al, al); return; }
  v = min(v + glow * .35 * (1. - uDark), 1.); o = vec4(v * al, gl * al, 0., al);
}
