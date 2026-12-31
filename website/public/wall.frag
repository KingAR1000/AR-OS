// SPDX-License-Identifier: GPL-3.0-or-later
// The Shoreline wallpaper of AR OS, live. The bands are parallel to one curve, so a single
// signed distance gives all of them. Same picture as packages/ar-os-theme/gen/shoreline.py.
precision highp float;
uniform vec2 size;    // pixels
uniform float flow;   // moves the bands across, in picture heights
uniform float day;    // the bands left of this distance are in daylight
uniform vec2 light;   // direction the light comes from
const float R = 1.15, STEP = .42, HALF = .105;
const vec2 N = vec2(.68200, .73135), T = vec2(-.73135, .68200), O1 = vec2(-.17, -.37), O2 = vec2(1.358, 1.35);

vec3 shore(vec2 p) {  // distance, normal
  vec2 a = p - O1, b = p - O2;
  if (dot(a, T) < 0.) return p.y < O1.y ? vec3(p.x - .98, 1., 0.) : vec3(length(a) - R, normalize(a));
  if (dot(b, T) > 0.) return p.y > O2.y ? vec3(p.x - .208, 1., 0.) : vec3(R - length(b), -normalize(b));
  return vec3(dot(a, N) - R, N);
}
float lit(vec2 n) { return .5 + .5 * dot(n, light); }

void main() {
  float aspect = size.x / size.y, zoom = max(1., .95 / aspect), px = zoom / size.y;
  vec2 p = (vec2(gl_FragCoord.x, size.y - gl_FragCoord.y) / size.y - vec2(.5 * aspect, .5)) * zoom + vec2(.8, .5);
  vec3 s = shore(p);
  float c = mod(s.x + flow + .5 * STEP, STEP) - .5 * STEP, way = c < 0. ? -1. : 1.;
  float d = abs(c) - HALF, far = STEP - abs(c) - HALF;        // to this band, and to the one across the gap
  float g = lit(s.yz * way), h = lit(-s.yz * way);
  float o = max(d, 0.), i = max(-d, 0.), cover = clamp(.5 - d / px, 0., 1.);
  float sweep = .82 + .18 * sin(p.x * 2. + p.y * 1.1 + .5), edge = exp(-pow(d / max(px, .000625), 2.));

  float glow = (.10 + .56 * pow(g, 1.45)) * exp(-pow(o / .078, 1.3));
  float back = (.10 + .56 * pow(h, 1.45)) * exp(-pow(max(far, 0.) / .078, 1.3));
  float n = .004 + (1. - (1. - glow * sweep) * (1. - back * sweep)) * .996;
  n = mix(n, .004 + (.055 * pow(1. - g, 2.) + .012) * exp(-pow(i / .055, 1.2)), cover);
  n += edge * (.06 + .62 * pow(g, 2.2)) * sweep;

  float sh = (1. - (.03 + .34 * pow(1. - g, 1.6)) * exp(-pow(o / .075, 1.15))) * (1. - (.03 + .34 * pow(1. - h, 1.6)) * exp(-pow(max(far, 0.) / .075, 1.15)));
  float l = mix(.93 * sh, .945 - .05 * (1. - g) * exp(-i / .05) + .025 * g * exp(-i / .04), cover) + edge * (.03 + .12 * g);

  float w = day - s.x, on = clamp(.5 + w / px, 0., 1.);
  vec3 col = mix(n * vec3(.94, .96, 1.), l * vec3(.985, .99, 1.), on);
  col += (exp(-pow(w / (2. * px), 2.)) * .8 + exp(-abs(w) / .07) * .22 * (1. - on)) * step(-1.5, day) * step(day, 1.8);
  float r = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
  gl_FragColor = vec4(col + (r - .5) / 255., 1.);
}
