#version 140
// SPDX-License-Identifier: GPL-3.0-or-later
// The window arrives as one picture: shadow, frame and content. In the two lower corners, what lies
// outside the curve is replaced by the shadow from just outside the window, and the hairline follows the curve.
uniform sampler2D sampler;
uniform float scale;
in vec2 texcoord0;
out vec4 fragColor;

const vec4 room = vec4(46.0, 37.0, 46.0, 55.0);            // shadow around the window: left, top, right, bottom
const float r = 11.0;

void main()
{
    fragColor = texture(sampler, texcoord0);
    vec2 size = vec2(textureSize(sampler, 0)) / scale;
    vec2 p = vec2(texcoord0.x * size.x, (1.0 - texcoord0.y) * size.y);
    float bottom = size.y - room.w, side = p.x < size.x * 0.5 ? room.x : size.x - room.z;
    float inward = p.x < size.x * 0.5 ? 1.0 : -1.0;
    vec2 centre = vec2(side + inward * r, bottom - r), d = p - centre;
    if (d.y <= 0.0 || d.x * inward >= 0.0 || p.y > bottom + 1.0 || (p.x - side) * inward < -1.0) {
        return;
    }
    float far = length(d), out_ = far - r, pixel = 0.5 / scale;
    if (out_ < -1.5) {
        return;
    }
    float down = d.y * d.y / (far * far), reach = max(out_, 0.0) + 0.5;
    vec2 a = vec2(side - inward * reach, centre.y), b = vec2(centre.x, bottom + reach), line = vec2(side + inward * 0.5, centre.y);
    vec4 shadow = mix(texture(sampler, vec2(a.x, size.y - a.y) / size), texture(sampler, vec2(b.x, size.y - b.y) / size), down);
    vec4 hair = texture(sampler, vec2(line.x, size.y - line.y) / size);
    vec4 inside = mix(fragColor, hair, smoothstep(-1.0 - pixel, -1.0 + pixel, out_));
    fragColor = mix(inside, shadow, smoothstep(-pixel, pixel, out_));
}
