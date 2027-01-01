// SPDX-License-Identifier: GPL-3.0-or-later
// Rounds the two lower corners of windows. KWin draws the window to a texture, only again when it changed, and a
// shader cuts the corners. Blur would show as a square patch behind all four round corners, so what was there before
// is kept and put back. Maximized, tiled and full-screen windows are left alone and cost nothing.
#include <core/output.h>
#include <core/rendertarget.h>
#include <core/renderviewport.h>
#include <effect/effecthandler.h>
#include <effect/effectwindow.h>
#include <effect/offscreeneffect.h>
#include <opengl/glframebuffer.h>
#include <opengl/glshader.h>
#include <opengl/glshadermanager.h>
#include <opengl/gltexture.h>
#include <opengl/openglcontext.h>

#include <QVector4D>
#include <array>
#include <cmath>
#include <unordered_set>

namespace KWin
{

static constexpr int Radius = 11;       // the same as RADIUS_WINDOW in the theme

static const QByteArray Cut = R"(#version 140
#include "colormanagement.glsl"
#include "saturation.glsl"
uniform sampler2D sampler;
uniform vec4 modulation;
uniform float scale;
uniform vec4 room;          // shadow around the window: left, top, right, bottom
uniform float r;
in vec2 texcoord0;
out vec4 fragColor;

// What lies outside the curve becomes the shadow from just outside the window, and the hairline follows the curve.
vec4 cut()
{
    vec4 own = texture(sampler, texcoord0);
    vec2 size = vec2(textureSize(sampler, 0)) / scale;
    vec2 p = vec2(texcoord0.x * size.x, (1.0 - texcoord0.y) * size.y);
    bool left = p.x < size.x * 0.5;
    float bottom = size.y - room.w, side = left ? room.x : size.x - room.z, inward = left ? 1.0 : -1.0;
    vec2 centre = vec2(side + inward * r, bottom - r), d = p - centre;
    if (d.y <= 0.0 || d.x * inward >= 0.0 || p.y > bottom + 1.0 || (p.x - side) * inward < -1.0) {
        return own;
    }
    float far = length(d), beyond = far - r, pixel = 0.5 / scale;
    if (beyond < -1.5) {
        return own;
    }
    vec4 shadow = vec4(0.0);
    if (room.w > 1.0 && (left ? room.x : room.z) > 1.0) {
        float down = d.y * d.y / (far * far), reach = max(beyond, 0.0) + 0.5;
        vec2 a = vec2(side - inward * reach, centre.y), b = vec2(centre.x, bottom + reach);
        shadow = mix(texture(sampler, vec2(a.x, size.y - a.y) / size), texture(sampler, vec2(b.x, size.y - b.y) / size), down);
    }
    vec2 line = vec2(side + inward * 0.5, centre.y);
    vec4 hair = texture(sampler, vec2(line.x, size.y - line.y) / size);
    vec4 inside = mix(own, hair, smoothstep(-1.0 - pixel, -1.0 + pixel, beyond));
    return mix(inside, shadow, smoothstep(-pixel, pixel, beyond));
}

void main()
{
    vec4 c = sourceEncodingToNitsInDestinationColorspace(cut());
    c = adjustSaturation(c) * modulation;
    fragColor = nitsToDestinationEncoding(c);
}
)";

// Puts back what was behind the corners, only outside the curve. The texture holds the four corners, two by two.
static const QByteArray Patch = R"(#version 140
uniform sampler2D sampler;
uniform float r;
uniform float room;         // size of one corner in the texture, one pixel more than r
uniform float scale;
in vec2 texcoord0;
out vec4 fragColor;

void main()
{
    vec2 p = vec2(texcoord0.x, 1.0 - texcoord0.y) * 2.0, d = abs(p - 1.0) * room - (room - r - 1.0);
    bool curve = d.x > 0.0 && d.y > 0.0;
    fragColor = texture(sampler, texcoord0) * (curve ? smoothstep(-0.5 / scale, 0.5 / scale, length(d) - r) : 0.0);
}
)";

class Corners : public OffscreenEffect
{
    Q_OBJECT
public:
    Corners()
    {
        m_shader = ShaderManager::instance()->generateCustomShader(
            ShaderTrait::MapTexture | ShaderTrait::Modulate | ShaderTrait::AdjustSaturation | ShaderTrait::TransformColorspace, QByteArray(), Cut);
        if (!m_shader || !m_shader->isValid()) {
            m_shader.reset();
            return;
        }
        m_patch = ShaderManager::instance()->generateCustomShader(ShaderTrait::MapTexture, QByteArray(), Patch);
        connect(effects, &EffectsHandler::windowAdded, this, &Corners::watch);
        connect(effects, &EffectsHandler::windowDeleted, this, [this](EffectWindow *w) { m_round.erase(w); });
        const auto all = effects->stackingOrder();
        for (EffectWindow *w : all) {
            watch(w);
        }
    }

    static bool supported()
    {
        const auto *gl = effects->openglContext();
        return OffscreenEffect::supported() && gl && !gl->isOpenGLES() && gl->glslVersion() >= Version(1, 40);
    }

    // After blur, which has to see the real screen behind the window.
    int requestedEffectChainPosition() const override { return 99; }
    bool isActive() const override { return !m_round.empty(); }

    void prePaintWindow(EffectWindow *w, WindowPrePaintData &data, std::chrono::milliseconds time) override
    {
        if (m_round.contains(w)) {      // what is behind the corners shows, so it has to be drawn
            const QRect f = w->frameGeometry().toAlignedRect();
            data.opaque -= QRect(f.left(), f.bottom() + 1 - Radius, Radius, Radius);
            data.opaque -= QRect(f.right() + 1 - Radius, f.bottom() + 1 - Radius, Radius, Radius);
        }
        effects->prePaintWindow(w, data, time);
    }

    // Comes before anything of the window is drawn, blur included.
    void paintWindow(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w, int mask, QRegion region, WindowPaintData &data) override
    {
        m_kept = nullptr;
        const bool still = data.xScale() == 1.0 && data.yScale() == 1.0 && data.xTranslation() == 0.0 && data.yTranslation() == 0.0 && data.rotationAngle() == 0.0;
        if (still && m_patch && m_patch->isValid() && m_round.contains(w)) {
            keep(target, viewport, w);
        }
        effects->paintWindow(target, viewport, w, mask, region, data);
        m_kept = nullptr;
    }

    void drawWindow(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w, int mask, const QRegion &region, WindowPaintData &data) override
    {
        if (m_kept == w) {
            m_kept = nullptr;
            putBack(viewport);
        }
        if (m_round.contains(w)) {
            const QRectF f = w->frameGeometry(), e = w->expandedGeometry();
            ShaderBinder binder(m_shader.get());
            m_shader->setUniform("scale", float(w->screen() ? w->screen()->scale() : 1.0));
            m_shader->setUniform("r", float(Radius));
            m_shader->setUniform("room", QVector4D(f.left() - e.left(), f.top() - e.top(), e.right() - f.right(), e.bottom() - f.bottom()));
        }
        OffscreenEffect::drawWindow(target, viewport, w, mask, region, data);
    }

private:
    static constexpr int Room = Radius + 1;

    void keep(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w)
    {
        const int size = std::ceil(Room * viewport.scale());
        const GLenum format = target.texture() ? target.texture()->internalFormat() : GL_RGBA8;
        if (!m_behind || m_size != size || m_texture->internalFormat() != format) {
            m_behind.reset();
            m_texture = GLTexture::allocate(format, QSize(size, size) * 2);
            if (!m_texture) {
                return;
            }
            m_texture->setFilter(GL_LINEAR);
            m_texture->setWrapMode(GL_CLAMP_TO_EDGE);
            m_behind = std::make_unique<GLFramebuffer>(m_texture.get());
            m_size = size;
        }
        if (!m_behind->valid()) {
            return;
        }
        const QRect f = w->frameGeometry().toRect().adjusted(-1, -1, 1, 1);
        m_corner = {f.topLeft(), QPoint(f.right() + 1 - Room, f.top()), QPoint(f.left(), f.bottom() + 1 - Room), QPoint(f.right() + 1 - Room, f.bottom() + 1 - Room)};
        for (int i = 0; i < 4; ++i) {
            if (!m_behind->blitFromRenderTarget(target, viewport, QRect(m_corner[i], QSize(Room, Room)), QRect(i % 2 * size, i / 2 * size, size, size))) {
                return;
            }
        }
        m_kept = w;
    }

    void putBack(const RenderViewport &viewport)
    {
        const double scale = viewport.scale();
        ShaderBinder binder(m_patch.get());
        m_patch->setUniform("r", float(Radius));
        m_patch->setUniform("room", float(Room));
        m_patch->setUniform("scale", float(scale));
        glEnable(GL_BLEND);
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        for (int i = 0; i < 4; ++i) {
            QMatrix4x4 place = viewport.projectionMatrix();
            place.translate(std::round(m_corner[i].x() * scale), std::round(m_corner[i].y() * scale));
            m_patch->setUniform(GLShader::Mat4Uniform::ModelViewProjectionMatrix, place);
            m_texture->render(QRectF(i % 2 * m_size, i / 2 * m_size, m_size, m_size), infiniteRegion(), QSizeF(m_size, m_size), 1);
        }
        glDisable(GL_BLEND);
    }

    void watch(EffectWindow *w)
    {
        connect(w, &EffectWindow::windowFrameGeometryChanged, this, &Corners::update);
        connect(w, &EffectWindow::windowMaximizedStateChanged, this, &Corners::update);
        connect(w, &EffectWindow::windowFullScreenChanged, this, &Corners::update);
        connect(w, &EffectWindow::windowDecorationChanged, this, &Corners::update);
        update(w);
    }

    void update(EffectWindow *w)
    {
        if (w->isDeleted()) {           // closing: keep the corners until it is gone
            return;
        }
        const QRectF f = w->frameGeometry(), all = effects->clientArea(MaximizeArea, w);
        const bool tall = f.top() <= all.top() + 1 && f.bottom() >= all.bottom() - 1;       // maximized or beside another window
        const bool on = w->hasDecoration() && !w->isFullScreen() && !tall;
        if (on == m_round.contains(w)) {
            return;
        }
        if (on) {
            m_round.insert(w);
            redirect(w);
            setShader(w, m_shader.get());
        } else {
            m_round.erase(w);
            unredirect(w);
        }
        w->addRepaintFull();
    }

    std::unique_ptr<GLShader> m_shader, m_patch;
    std::unordered_set<EffectWindow *> m_round;
    std::unique_ptr<GLTexture> m_texture;           // what was behind the four corners
    std::unique_ptr<GLFramebuffer> m_behind;
    std::array<QPoint, 4> m_corner;
    int m_size = 0;
    EffectWindow *m_kept = nullptr;
};

KWIN_EFFECT_FACTORY_SUPPORTED(Corners, "corners.json", return Corners::supported();)

}

#include "corners.moc"
