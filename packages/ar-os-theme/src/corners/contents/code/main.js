// SPDX-License-Identifier: GPL-3.0-or-later
// Only windows with the AR OS frame are changed: its shadow has a known size. Maximized and
// full-screen windows are left alone, so films and games keep the direct way to the screen.
"use strict";

class Corners {
    constructor() {
        this.shader = effect.addFragmentShader(Effect.MapTexture, "corners.frag");
        effects.windowAdded.connect(w => this.watch(w));
        effects.stackingOrder.forEach(w => this.watch(w));
    }
    watch(w) {
        if (!w.hasDecoration && !w.managed) { return; }
        this.update(w);
        w.windowMaximizedStateChanged.connect(() => this.update(w));
        w.windowFullScreenChanged.connect(() => this.update(w));
        w.windowDecorationChanged.connect(() => this.update(w));
        w.minimizedChanged.connect(() => this.update(w));
    }
    update(w) {
        const g = w.geometry, s = w.screen ? w.screen.geometry : g;
        const on = w.hasDecoration && !w.fullScreen && !w.minimized && !w.deleted && g.height < s.height - 40;
        if (on && !w.arosCorners) {
            effect.setUniform(this.shader, "scale", w.screen ? w.screen.devicePixelRatio : 1);
            w.arosCorners = set({window: w, duration: 1, animations: [{type: Effect.Shader, fragmentShader: this.shader, from: 1, to: 1}]});
        } else if (!on && w.arosCorners) {
            cancel(w.arosCorners);
            w.arosCorners = undefined;
        }
    }
}
new Corners();
