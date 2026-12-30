uniform sampler2D uH; uniform vec4 uGrid;                 // first tile x, y, step, points in a row
out vec3 vP;
void main() {
  int c = int(uGrid.w); vec2 t = uGrid.xy + vec2(gl_VertexID % c, gl_VertexID / c) * uGrid.z; float h = max(textureLod(uH, t / SPAN, 0.).r, 0.); vP = vec3(t, h);
  gl_Position = place(vec2((t.x - t.y) * 64., (t.x + t.y) * 32. - h * UP)); gl_Position.z = depthOf(deep(t.x + t.y, h) - .02) * 2. - 1.;
}
