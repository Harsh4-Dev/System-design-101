uniform vec4 uRect; out vec2 p;
void main() { vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; p = c * (uRect.zw + 44.); vec2 s = (uRect.xy + p) / uView * 2. - 1.; gl_Position = vec4(s.x, -s.y, 0., 1.); }
