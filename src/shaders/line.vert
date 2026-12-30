layout(location=0) in vec4 a0; layout(location=1) in vec4 a1; layout(location=2) in vec4 a2; // from x, y, z, half width / to, style / distance at both ends, how much is drawn, load
out vec2 p; flat out vec4 S; flat out vec4 C; uniform float uFlip;
void main() {
  vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1), a = vec2((a0.x - a0.y) * 64., (a0.x + a0.y) * 32. - a0.z * UP * uFlip), b = vec2((a1.x - a1.y) * 64., (a1.x + a1.y) * 32. - a1.z * UP * uFlip), d = b - a; float L = max(length(d), .001); d /= L; vec2 n = vec2(-d.y, d.x); float r = a0.w * 1.6 + 2. / uCam.z;
  p = vec2(mix(-r, L + r, q.x), mix(-r, r, q.y)); S = vec4(L, a2.xy, a0.x * 3.1); C = vec4(a0.w, a1.w, a2.zw); float u = clamp(p.x / L, 0., 1.); vec3 m = mix(a0.xyz, a1.xyz, u); gl_Position = place(a + d * p.x + n * p.y); gl_Position.z = depthOf(deep(m.x + m.y, m.z) + (a1.w > 3.5 ? .3 : .12)) * 2. - 1.;
}
