in vec2 p; flat in vec4 D; flat in vec4 E; out vec4 o;    // shapes 0-6: what a request is; 8 smoke, 9 dust, 10 leaf, 11 splash, 12 bird, 13 its shadow, 14 blot
void main() {
  vec2 q = p; float d, a, v = .035, g = 0.; int k = int(D.x + .5);
  if (k < 8) {
    if (k == 0) d = length(q) - .8; else if (k == 1) d = max(abs(q.x), abs(q.y)) - .75; else if (k == 2) d = abs(length(q) - .72) - .24; else if (k == 3) d = abs(q.x) + abs(q.y) - 1.; else if (k == 4) d = max(abs(q.x) * .87 + q.y * .5, -q.y) - .55; else if (k == 5) d = min(max(abs(q.x + q.y), abs(q.x - q.y) - 1.4), max(abs(q.x - q.y), abs(q.x + q.y) - 1.4)) - .34; else d = length(q) - .55;
    float along = dot(p, -normalize(D.yz + 1e-5)), side = abs(dot(p, vec2(-D.z, D.y))), tail = smoothstep(2.3, .2, along) * step(0., along) * (1. - smoothstep(.2, .55, side)) * .5, ink = 1. - smoothstep(-.12, .12, d), halo = 1. - smoothstep(.2, .62, d); a = max(max(ink, halo * .85), tail) * D.w; float m = max(ink, tail * (1. - halo)); v = mix(mix(.98, .03, m), mix(.05, .98, m), uDark); g = m * uDark;
    float gleam = 1. - smoothstep(.0, .3, length(q - vec2(-.25, -.3))); v = mix(v, .8, gleam * ink * .5 * (1. - uDark));
  } else if (k == 8 || k == 9) { float r = length(p) / 2.2, n = fb(p * 14. + E.x * 90. + E.y * 14.); a = smoothstep(1., .1, r + (n - .5) * 1.1) * D.w * (k == 8 ? .5 : .42); float side = smoothstep(-.8, .8, dot(p, normalize(vec2(-.5, -.8))) * .5 + (n - .5) * 2.); v = k == 8 ? mix(.42, .93, side) : mix(.55, .86, side); }
  else if (k == 10) { float t = E.x * 6.28 + E.y * 9.; q = mat2(cos(t), -sin(t), sin(t), cos(t)) * q; q.y *= 1.4 + sin(t * 3.); d = length(q * vec2(.6, 1.5)) - .8; a = (1. - smoothstep(-.2, .2, d)) * D.w; v = .25 + E.x * .5; }
  else if (k == 11) { d = length(q) - .9; a = (1. - smoothstep(-.3, .3, d)) * D.w; v = .4; }
  else if (k == 12) { float c = D.y, s = D.z; float f = sin(E.y) * .75; float x = abs(q.x); float wing = -f * x * .55 + x * x * .10 * sign(f); float body = length((q - vec2(0, .05)) * vec2(1.6, 2.6)) - .55; d = min(abs(q.y - wing) - .24 * (1. - x / 2.1), body * .4); d = max(d, x - 2.05); a = (1. - smoothstep(-.05, .10, d)) * D.w; v = .08; }
  else if (k == 13) { a = smoothstep(1., 0., length(p * vec2(1., 2.)) / 1.6) * .22 * D.w; o = vec4(0., 0., a, a); return; }
  else if (k == 15) { float r = length(p * vec2(1., 2.)) / 2.3; if (r > 1.) discard; a = pow(1. - r, 1.7) * .32 * D.w * (.86 + .14 * sin(uTime * 7. + E.x * 40.) * sin(uTime * 3.1 + E.x * 9.)); o = vec4(0., a, 0., 0.); return; }   // light on the ground
  else { float n = fb(p * 9. + E.x * 90.); d = length(p * vec2(1., 2.)) - 1.3 * E.y + (n - .5) * 1.5; a = (1. - smoothstep(-.1, .12, d)) * D.w * .75; v = .06; }
  if (a < .008) discard; o = vec4(v * a, g * a, 0., a);
}
