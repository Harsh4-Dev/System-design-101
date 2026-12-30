in vec2 v; out vec4 o; uniform sampler2D uTex; uniform float uLayer;    // tone from the left half, relief from the right
float hh(vec2 q) { q = fract(q); q = clamp(q, .001, .999); return texture(uTex, (vec2(mod(uLayer, 4.), floor(uLayer / 4.)) + q) / vec2(8., 2.) + vec2(.5, 0.)).r; }
void main() { vec2 q = clamp(v, .001, .999); float e = 1.2 / 512., t = texture(uTex, (vec2(mod(uLayer, 4.), floor(uLayer / 4.)) + q) / vec2(8., 2.)).r; o = vec4(t, .5 + clamp((hh(v - vec2(e, 0)) - hh(v + vec2(e, 0))) * 2.2, -.5, .5), .5 + clamp((hh(v - vec2(0, e)) - hh(v + vec2(0, e))) * 2.2, -.5, .5), 1.); }
