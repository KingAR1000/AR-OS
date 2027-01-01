// SPDX-License-Identifier: GPL-3.0-or-later
// Cool Glass: panels and pop-ups of the desktop look like thick, clear glass. Before KWin's blur covers it, what is behind
// them is copied. A shader draws it again below the panel: bent at the edge like a lens, with the colours split a little,
// soft in the middle, and with light on the rim. Only the desktop's own panels and pop-ups get it. All else costs nothing.
#include <core/output.h>
#include <core/rendertarget.h>
#include <core/renderviewport.h>
#include <effect/effecthandler.h>
#include <effect/effectwindow.h>
#include <opengl/glframebuffer.h>
#include <opengl/glshader.h>
#include <opengl/glshadermanager.h>
#include <opengl/gltexture.h>
#include <opengl/openglcontext.h>
#include <wayland/blur.h>
#include <wayland/surface.h>

#include <QGuiApplication>
#include <QPalette>
#include <QVector4D>
#include <cmath>
#include <unordered_map>

namespace KWin
{

static constexpr int RadiusDock = 15, RadiusPopup = 14;      // the same as in the theme

static const QByteArray Lens = R"(#version 140
uniform sampler2D sampler;
uniform vec2 size;          // of the glass, in pixels
uniform vec4 box;           // its edges: left, top, right, bottom. Those at the edge of the screen lie far outside.
uniform float r;
uniform float scale;
uniform float soft;         // how far the middle is blurred
uniform float opacity;
uniform float dark;         // 1 with the dark look
uniform float calm;         // how much the middle gives way to the text on it
in vec2 texcoord0;
out vec4 fragColor;

float far(vec2 p)           // from the edge, negative inside
{
    vec2 q = abs(p - (box.xy + box.zw) * 0.5) - (box.zw - box.xy) * 0.5 + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

vec3 see(vec2 p, float blur, float turn)
{
    vec3 sum = vec3(0.0);
    float level = max(log2(blur * 0.5), 0.0);
    for (int i = 0; i < 16; ++i) {
        float a = float(i) * 2.39996 + turn;
        vec2 q = p + vec2(cos(a), sin(a)) * blur * sqrt((float(i) + 0.5) / 16.0);
        q = clamp(q, vec2(0.5), size - 0.5) / size;
        sum += textureLod(sampler, vec2(q.x, 1.0 - q.y), level).rgb;
    }
    return sum / 16.0;
}

void main()
{
    vec2 p = vec2(texcoord0.x, 1.0 - texcoord0.y) * size;
    float d = far(p), cover = smoothstep(0.5, -0.5, d);
    if (cover <= 0.0) {
        discard;
    }
    vec2 e = vec2(0.5, 0.0), n = vec2(far(p + e.xy) - far(p - e.xy), far(p + e.yx) - far(p - e.yx));
    n /= max(length(n), 0.001);
    float wide = min(20.0 * scale, min(size.x, size.y) * 0.42);          // of the curved edge
    float t = clamp(1.0 + d / wide, 0.0, 1.0);                           // 0 in the flat middle, 1 at the rim
    float bend = (1.0 - sqrt(max(1.0 - t * t, 0.0))) * wide * 1.7;
    float blur = mix(soft, 1.6, smoothstep(0.0, 0.8, t)) * scale;
    vec3 c;
    if (bend > 0.3) {                                                    // glass bends blue more than red
        c = vec3(see(p - n * bend * 0.92, blur, 0.0).r, see(p - n * bend, blur, 0.0).g, see(p - n * bend * 1.08, blur, 0.0).b);
    } else {
        c = see(p, blur, 0.0);
    }
    c = mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, 1.25);        // colours glow through
    float ease = calm * (1.0 - 0.6 * t);                                 // white text needs it dark below, black text light
    c = dark > 0.5 ? c * (1.0 - ease * smoothstep(0.1, 0.9, dot(c, vec3(0.2126, 0.7152, 0.0722)))) : mix(c, vec3(1.0), ease * 0.8);
    float side = dot(n, normalize(vec2(-0.55, -0.83)));                  // light comes from the upper left, and leaves below
    float shine = side > 0.0 ? side * side : side * side * 0.55;
    float rim = smoothstep(-2.2 * scale, -0.6 * scale, d);
    c += vec3(shine) * (rim * 0.6 + t * t * t * 0.14);
    c -= vec3(1.0 - shine) * t * t * 0.04;
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0) * cover * opacity;
}
)";

class Glass : public Effect
{
    Q_OBJECT
public:
    Glass()
    {
        m_shader = ShaderManager::instance()->generateCustomShader(ShaderTrait::MapTexture, QByteArray(), Lens);
        if (!m_shader || !m_shader->isValid()) {
            m_shader.reset();
            return;
        }
        connect(effects, &EffectsHandler::windowDeleted, this, [this](EffectWindow *w) {
            if (m_behind.contains(w)) {
                effects->makeOpenGLContextCurrent();
                m_behind.erase(w);
            }
        });
        effects->addRepaintFull();
    }

    ~Glass() override
    {
        effects->makeOpenGLContextCurrent();
        m_behind.clear();
        effects->addRepaintFull();
    }

    static bool supported()
    {
        const auto *gl = effects->openglContext();
        return gl && !gl->isOpenGLES() && gl->glslVersion() >= Version(1, 40) && gl->supportsBlits();
    }

    int requestedEffectChainPosition() const override { return 21; }        // right after blur, to draw on top of it
    bool isActive() const override { return m_shader && !effects->isScreenLocked(); }

    void paintWindow(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w, int mask, QRegion region, WindowPaintData &data) override
    {
        m_now = nullptr;
        const bool still = data.xScale() == 1.0 && data.yScale() == 1.0 && data.xTranslation() == 0.0 && data.yTranslation() == 0.0 && !(mask & PAINT_WINDOW_TRANSFORMED);
        if (still && !effects->activeFullScreenEffect()) {
            keep(target, viewport, w, region);
        }
        effects->paintWindow(target, viewport, w, mask, region, data);
        m_now = nullptr;
    }

    void drawWindow(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w, int mask, const QRegion &region, WindowPaintData &data) override
    {
        if (m_now == w) {
            m_now = nullptr;
            draw(viewport, w, region, w->opacity() * data.opacity());
        }
        effects->drawWindow(target, viewport, w, mask, region, data);
    }

private:
    struct Behind
    {
        std::unique_ptr<GLTexture> texture;
        std::unique_ptr<GLFramebuffer> buffer;
        QRect place;
    };

    // The glass is where the desktop asks for blur.
    static QRect glassOf(const EffectWindow *w)
    {
        SurfaceInterface *surface = w->surface();
        if (w->isDesktop() || w->isTooltip() || w->hasDecoration() || !surface || !surface->blur()) {
            return QRect();
        }
        const QString app = w->windowClass();
        if (!app.contains(QLatin1String("plasmashell")) && !app.contains(QLatin1String("krunner"))) {
            return QRect();
        }
        const QRect all = w->contentsRect().toRect(), part = surface->blur()->region().boundingRect();
        return (part.isEmpty() ? all : part.translated(all.topLeft()) & all).translated(w->pos().toPoint());
    }

    void keep(const RenderTarget &target, const RenderViewport &viewport, EffectWindow *w, const QRegion &region)
    {
        const QRect place = glassOf(w);
        const QRect screen = viewport.renderRect().toAlignedRect();
        if (place.width() < 24 || place.height() < 24 || !screen.contains(place)) {       // half on another screen: blur does
            return;
        }
        const double scale = viewport.scale();
        const QSize size(std::ceil(place.width() * scale), std::ceil(place.height() * scale));
        const GLenum format = target.texture() ? target.texture()->internalFormat() : GL_RGBA8;
        Behind &b = m_behind[w];
        QRegion fresh = region & place;
        if (!b.buffer || b.texture->size() != size || b.texture->internalFormat() != format || b.place != place) {
            b = Behind();
            b.texture = GLTexture::allocate(format, size, 5);
            if (!b.texture) {
                return;
            }
            b.texture->setFilter(GL_LINEAR_MIPMAP_LINEAR);
            b.texture->setWrapMode(GL_CLAMP_TO_EDGE);
            b.buffer = std::make_unique<GLFramebuffer>(b.texture.get());
            b.place = place;
            fresh = place;
        }
        if (!b.buffer->valid()) {
            return;
        }
        for (const QRect &part : fresh) {
            const QRect to = QRectF((part.x() - place.x()) * scale, (part.y() - place.y()) * scale, part.width() * scale, part.height() * scale).toAlignedRect() & QRect(QPoint(), size);
            if (!b.buffer->blitFromRenderTarget(target, viewport, part, to)) {
                return;
            }
        }
        if (!fresh.isEmpty()) {
            b.texture->bind();
            b.texture->generateMipmaps();
            b.texture->unbind();
        }
        m_now = w;
    }

    void draw(const RenderViewport &viewport, EffectWindow *w, const QRegion &region, double opacity)
    {
        const Behind &b = m_behind[w];
        const double scale = viewport.scale();
        const QSize size = b.texture->size();
        const QRect screen = viewport.renderRect().toAlignedRect();
        const float out = 200 * scale;
        const auto edge = [out](bool touches, float at, float direction) { return touches ? at + direction * out : at; };
        ShaderBinder binder(m_shader.get());
        m_shader->setUniform("size", QVector2D(size.width(), size.height()));
        m_shader->setUniform("box", QVector4D(edge(b.place.left() <= screen.left(), 0, -1), edge(b.place.top() <= screen.top(), 0, -1),
                                              edge(b.place.right() >= screen.right(), size.width(), 1), edge(b.place.bottom() >= screen.bottom(), size.height(), 1)));
        m_shader->setUniform("r", float((w->isDock() ? RadiusDock : RadiusPopup) * scale));
        m_shader->setUniform("scale", float(scale));
        m_shader->setUniform("soft", w->isDock() ? 7.0f : 15.0f);
        m_shader->setUniform("calm", w->isDock() ? 0.35f : 0.62f);
        m_shader->setUniform("dark", QGuiApplication::palette().color(QPalette::Window).lightness() < 128 ? 1.0f : 0.0f);
        m_shader->setUniform("opacity", float(opacity));
        QMatrix4x4 place = viewport.projectionMatrix();
        place.translate(std::round(b.place.x() * scale), std::round(b.place.y() * scale));
        m_shader->setUniform(GLShader::Mat4Uniform::ModelViewProjectionMatrix, place);
        glEnable(GL_BLEND);
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        const bool clip = region != infiniteRegion();
        if (clip) {
            glEnable(GL_SCISSOR_TEST);
        }
        b.texture->render(QRectF(QPointF(), QSizeF(size)), clip ? viewport.mapToRenderTarget(region) : region, QSizeF(size), clip);
        if (clip) {
            glDisable(GL_SCISSOR_TEST);
        }
        glDisable(GL_BLEND);
    }

    std::unique_ptr<GLShader> m_shader;
    std::unordered_map<EffectWindow *, Behind> m_behind;
    EffectWindow *m_now = nullptr;
};

KWIN_EFFECT_FACTORY_SUPPORTED(Glass, "glass.json", return Glass::supported();)

}

#include "glass.moc"
