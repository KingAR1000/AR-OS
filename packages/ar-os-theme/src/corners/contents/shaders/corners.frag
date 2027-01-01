// SPDX-License-Identifier: GPL-3.0-or-later
uniform sampler2D sampler;
uniform float scale;
varying vec2 texcoord0;

void main()
{
    gl_FragColor = texture2D(sampler, texcoord0) * min(scale * 100.0, 1.0);    // old drivers keep square corners
}
