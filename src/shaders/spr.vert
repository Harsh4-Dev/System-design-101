layout(location=0) in vec4 a0;                             // tile x, y, height, size (below 0: mirrored)
layout(location=1) in vec4 a1;                             // first frame, frames a second * 64 + frames, seed, foot x + 16 * foot y
layout(location=2) in vec4 a2;                             // painted in, load, broken, planned
layout(location=3) in vec4 a3;                             // busy, sway, lean, squash
uniform sampler2D uTab, uSeen; uniform float uLod, uFlip, uStage; uniform vec4 uFade[20];
out vec2 vUv; out vec2 vL; flat out vec4 vR, vS, vA, vB, vC; flat out vec2 vF;
void main() {
  int f = int(a1.x + .5); float n = mod(a1.y, 64.), fps = floor(a1.y / 64.); if (n > 1.5) f += int(mod(uTime * fps + a1.z * n, n));
  vec4 r = texelFetch(uTab, ivec2((f * 2) % 512, (f * 2) / 512), 0), q = texelFetch(uTab, ivec2((f * 2 + 1) % 512, (f * 2 + 1) / 512), 0); float size = abs(a0.w), k = size / q.z;
  vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1), l = (c * r.zw - q.xy) * k; vUv = (r.xy + c * r.zw) / 2048.; vL = l; vR = vec4(r.xy + .5, r.xy + r.zw - .5) / 2048.; vS = vec4(q.w, max(log2(q.z / (size * uCam.z * uDpr)) - .35, 0.) - uLod, q.y * k, a0.w < 0. ? 1. : 0.);
  float up = max(-l.y, 0.); if (a3.y > 0.) { float g = fb(a0.xy * .55 - uGone * .8) - .35; l.x += a3.y * g * up * up * .0011 * (uWind.x - uWind.y + .3) * 1.6 + a3.y * sin(uTime * 2.1 + a1.z * 40. + up * .03) * up * .006; }
  l *= vec2(1. - a3.w * .5, 1. + a3.w); if (a3.z != 0.) { float s = sin(a3.z), o = cos(a3.z); l = vec2(l.x * o - l.y * s, l.x * s + l.y * o); } if (a0.w < 0.) { l.x = -l.x; }
  vA = a2; vB = vec4(a3.x, a1.z, a0.x + a0.y, a0.z); vF = vec2(mod(a1.w, 16.), floor(a1.w / 16.)); if (uStage < .5) vA.x = min(vA.x, 2.) > 1.5 ? textureLod(uSeen, a0.xy / SPAN, 0.).r : a2.x;
  if (uStage > .5) { vec2 s = (a0.xy + l * uCam.z) / uView * 2.; gl_Position = vec4(s.x, -s.y, 0., 1.); } else { gl_Position = place(vec2((a0.x - a0.y) * 64., (a0.x + a0.y) * 32. - a0.z * UP * uFlip) + vec2(l.x, l.y * uFlip)); }
  int pg = int(q.w); vC = vec4(l, uFade[pg / 4][pg % 4], 0.);
}
