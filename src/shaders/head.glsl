#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray;
uniform vec3 uCam; uniform vec2 uView, uWind, uGone; uniform float uTime, uDark, uSun, uDpr;
uniform sampler2D uNoise;
float n1(vec2 p) { return texture(uNoise, p / 256.).r; }
float n2(vec2 p) { return texture(uNoise, p / 256.).g; }
float fb(vec2 p) { return n1(p) * .55 + n1(p * 2.13 + 17.) * .28 + n1(p * 4.7 + 5.) * .17; }
const float UP = 78.384, SPAN = 384.;                     // one tile of height in world px; tiles held in the maps
float deep(float s, float z) { return s * .612 + z * .5; } // nearness to the eye of a point at x + y = s, height z
float depthOf(float d) { return clamp(.5 - (d - deep(uCam.y / 32., 0.)) / 900., 0., 1.); }
vec4 place(vec2 w) { vec2 s = (w - uCam.xy) * uCam.z / uView * 2.; return vec4(s.x, -s.y, 0., 1.); }
