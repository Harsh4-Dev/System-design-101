in vec2 p; flat in vec4 S; flat in vec4 C; out vec4 o;    // C: half width, style (0 copper, 1 fibre, 2 sea, 3 air, 4 overhead), drawn, load
void main() {
  float e = max(.8 / uCam.z, .4), u = clamp(p.x, 0., S.x), at = mix(S.y, S.z, u / S.x), d = length(vec2(p.x - u, p.y)), rough = (n1(vec2(at * .35 + S.w, p.y * 1.4)) - .5) * C.x * .5, w = C.x * (1. + C.w * .6), a = 1. - smoothstep(w - e * .5, w + e * .5, d + rough), core = 0.;
  if (C.y == 1.) core = 1. - smoothstep(w * .15, w * .5, abs(p.y + w * .15));
  if (C.y == 0.) core = .35 * smoothstep(.55, .7, fract(at * .09 + p.y * .12)) * step(.55, uCam.z);    // the twist of a copper pair
  if (C.y == 2.) a *= smoothstep(.35, .5, fract(at / 34.)) * .8 + .2; if (C.y == 3.) a *= step(.55, fract(at / 11.)) * .7;
  float on = smoothstep(-6., 0., C.z - at); a *= on; float halo = C.y > 3.5 ? 0. : (1. - smoothstep(w, w + 1.6 / uCam.z + 1.2, d)) * .5 * on, al = max(a, halo); if (al < .01) discard;
  float v = mix(.93, mix(.06, .75, core), a / max(al, .001)); o = vec4(v * al, a * uDark * (C.y > 3.5 ? .04 : .34 + .3 * C.w + .3 * core), 0., al);
}
