in vec2 p; out vec4 o;
uniform vec4 uRect; uniform vec2 uPointer; uniform sampler2D uSharp, uSoft; uniform float uRadius, uBezel, uThick, uAlpha, uFrost, uHover;
float box(vec2 q, float g) { vec2 d = abs(q) - uRect.zw - g + uRadius; return length(max(d, 0.)) + min(max(d.x, d.y), 0.) - uRadius; }
vec2 outward(vec2 q) { vec2 d = abs(q) - uRect.zw + uRadius, g = d.x > 0. && d.y > 0. ? normalize(d) : d.x > d.y ? vec2(1, 0) : vec2(0, 1); return g * vec2(q.x < 0. ? -1. : 1., q.y < 0. ? -1. : 1.); }
vec2 at(vec2 q) { vec2 s = (uRect.xy + q) / uView; return vec2(s.x, 1. - s.y); }
void main() {
  float d = -box(p, 0.), cover = clamp(d * uDpr + .5, 0., 1.);
  // the soft pair of shadows outside: dark below right, light above left
  float lo = box(p - vec2(7, 10), 0.), hi = box(p + vec2(6, 7), 0.), dk = (1. - smoothstep(-18., 26., lo)) * (mix(.20, .62, uDark)), lt = (1. - smoothstep(-14., 20., hi)) * (mix(.75, .07, uDark));
  if (cover <= 0.) { float a = max(dk, lt * .8); vec3 c = vec3(mix(1., .55, uDark)) * lt * (1. - dk); o = vec4(c * uAlpha, clamp(dk + lt * (1. - dk), 0., 1.) * uAlpha); return; }
  vec2 n = outward(p), L = normalize(vec2(-.62, -.78)); float t = clamp(d / uBezel, 0., 1.), u = 1. - t, u4 = u * u * u * u;
  float height = sqrt(sqrt(max(1. - u4, 0.))), slope = u * u * u / max(pow(max(1. - u4, 1e-4), .75), 1e-3), a = atan(slope), b = asin(sin(a) / 1.5), bend = tan(a - b) * (uThick + height * uBezel * .6);
  vec2 off = n * bend, toP = p - uPointer; float near = uHover * exp(-dot(toP, toP) / 9000.); off -= toP * near * .3;
  float inner = smoothstep(.3, 1., t), clear = texture(uSharp, at(p + off)).r, frost = texture(uSoft, at(p + off * .6)).r, c = mix(clear, frost, inner * uFrost * (1. - .5 * near));
  // hold the middle near paper (or near black), so text always reads
  float held = mix(mix(c, .955, .82), mix(c, .085, .84), uDark); c = mix(c, held, .25 + .75 * smoothstep(.05, .9, t));
  float face = dot(n, L), line = exp(-max(d - .4, 0.) * 1.1), lip = u * u * u;
  c += line * mix(.16 + .5 * max(face, 0.), .10 + .5 * pow(max(face, 0.), 1.5) + .16 * pow(max(-face, 0.), 2.), uDark) + lip * (.03 + .14 * max(face, 0.)); c -= (lip * .16 + line * .20) * max(-face, 0.) * (mix(1., .5, uDark));
  c += (p.x + p.y) / (uRect.z + uRect.w) * -.012; o = vec4(vec3(clamp(c, 0., 1.)) * cover * uAlpha, cover * uAlpha);
}