// SPDX-License-Identifier: GPL-3.0-or-later
// Quick Look for Dolphin: select a file, press Space, see it. Space again closes it.
//
// Dolphin offers no way to bind a key to something of our own, but it loads every "overlay icon"
// extension into its process. This one adds no icons; it listens for Space in the list of files.
// PDF pages are drawn by pdftoppm, a process of its own, so a damaged file cannot take Dolphin down.
#include <KFileItem>
#include <KOverlayIconPlugin>

#include <QApplication>
#include <QDateTime>
#include <QDesktopServices>
#include <QDir>
#include <QElapsedTimer>
#include <QFile>
#include <QImageReader>
#include <QKeyEvent>
#include <QLocale>
#include <QMimeDatabase>
#include <QPointer>
#include <QProcess>
#include <QQmlContext>
#include <QQmlEngine>
#include <QQuickImageProvider>
#include <QQuickView>
#include <QScreen>
#include <QSize>
#include <QTimer>
#include <QWidget>

static constexpr int TextLimit = 256 * 1024;

class PdfPages : public QQuickImageProvider
{
public:
    PdfPages()
        : QQuickImageProvider(QQuickImageProvider::Image, QQuickImageProvider::ForceAsynchronousImageLoading)
    {
    }
    QImage requestImage(const QString &id, QSize *size, const QSize &wanted) override
    {
        const int cut = id.indexOf(QLatin1Char('/'));
        const QString page = id.left(cut), path = QString::fromUtf8(QByteArray::fromHex(id.mid(cut + 1).toLatin1()));
        QProcess p;
        p.start(QStringLiteral("pdftoppm"), {QStringLiteral("-f"), page, QStringLiteral("-l"), page, QStringLiteral("-singlefile"), QStringLiteral("-scale-to-x"),
                                             QString::number(qBound(200, wanted.width(), 2400)), QStringLiteral("-scale-to-y"), QStringLiteral("-1"), path});
        QImage image;
        if (p.waitForFinished(20000))
            image.loadFromData(p.readAllStandardOutput(), "PPM");
        else
            p.kill();
        *size = image.size();
        return image;
    }
};

class Look : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString kind MEMBER m_kind NOTIFY changed)       // image, video, audio, pdf, text, other, or empty
    Q_PROPERTY(QString name MEMBER m_name NOTIFY changed)
    Q_PROPERTY(QString icon MEMBER m_icon NOTIFY changed)
    Q_PROPERTY(QString facts MEMBER m_facts NOTIFY changed)
    Q_PROPERTY(QString text MEMBER m_text NOTIFY changed)
    Q_PROPERTY(QString hex MEMBER m_hex NOTIFY changed)
    Q_PROPERTY(QUrl url MEMBER m_url NOTIFY changed)
    Q_PROPERTY(int pages MEMBER m_pages NOTIFY changed)
    Q_PROPERTY(qreal ratio MEMBER m_ratio NOTIFY changed)        // height of a page for a width of 1
    Q_PROPERTY(bool moving MEMBER m_moving NOTIFY changed)
    Q_PROPERTY(QString language MEMBER m_language CONSTANT)
public:
    explicit Look(QObject *parent)
        : QObject(parent)
        , m_language(QLocale().name().left(2))
    {
    }
    Q_INVOKABLE void open()
    {
        QDesktopServices::openUrl(m_url);
        Q_EMIT closeMe();
    }
    Q_INVOKABLE void close()
    {
        Q_EMIT closeMe();
    }
    void clear()
    {
        m_kind.clear();
        m_text.clear();
        m_url.clear();
        Q_EMIT changed();
    }

    /// Reads what is needed to show this file and returns how large the window wants to be.
    QSize read(const KFileItem &item, const QSize &room)
    {
        m_text.clear();
        m_facts.clear();
        m_pages = 0;
        m_moving = false;
        m_url = item.mostLocalUrl();
        m_name = item.text();
        m_icon = item.iconName();
        m_kind = QStringLiteral("other");
        const QString path = m_url.toLocalFile();
        m_hex = QString::fromLatin1(path.toUtf8().toHex());
        const QMimeType type = item.determineMimeType();
        QStringList facts{type.comment()};
        QSize size(560, 300);
        if (item.isDir() && !path.isEmpty()) {
            const int n = QDir(path).entryList(QDir::AllEntries | QDir::NoDotAndDotDot).size();
            static const QHash<QString, QString> words{{QStringLiteral("nl"), QStringLiteral("onderdelen")}, {QStringLiteral("de"), QStringLiteral("Objekte")},
                                                       {QStringLiteral("es"), QStringLiteral("elementos")}, {QStringLiteral("fr"), QStringLiteral("éléments")}};
            facts << QString::number(n) + QLatin1Char(' ') + words.value(m_language, QStringLiteral("items"));
        } else {
            facts << QLocale().formattedDataSize(item.size(), 1, QLocale::DataSizeSIFormat);
        }
        facts << QLocale().toString(item.time(KFileItem::ModificationTime), QLocale::ShortFormat);
        if (!path.isEmpty() && !item.isDir()) {
            const QString mime = type.name();
            if (mime.startsWith(QLatin1String("image/"))) {
                QImageReader reader(path);
                reader.setAutoTransform(true);
                QSize real = reader.size();
                if (reader.transformation() & QImageIOHandler::TransformationRotate90)
                    real.transpose();
                if (reader.canRead()) {
                    m_kind = QStringLiteral("image");
                    m_moving = reader.supportsAnimation() && reader.imageCount() != 1;
                    if (real.isValid()) {
                        facts.insert(1, QStringLiteral("%1 × %2").arg(real.width()).arg(real.height()));
                        if (mime.startsWith(QLatin1String("image/svg")))
                            real.scale(room, Qt::KeepAspectRatio);
                        else if (real.width() > room.width() || real.height() > room.height())
                            real.scale(room, Qt::KeepAspectRatio);
                        size = real.expandedTo(QSize(320, 240));
                    } else {
                        size = room;
                    }
                }
            } else if (mime.startsWith(QLatin1String("video/"))) {
                m_kind = QStringLiteral("video");
                size = QSize(960, 540).scaled(room, Qt::KeepAspectRatio).boundedTo(QSize(960, 540));
            } else if (mime.startsWith(QLatin1String("audio/"))) {
                m_kind = QStringLiteral("audio");
                size = QSize(480, 300);
            } else if (type.inherits(QStringLiteral("application/pdf"))) {
                QProcess p;
                p.start(QStringLiteral("pdfinfo"), {path});
                if (p.waitForFinished(5000)) {
                    const QString out = QString::fromUtf8(p.readAllStandardOutput());
                    static const QRegularExpression pagesRe(QStringLiteral("^Pages:\\s+(\\d+)"), QRegularExpression::MultilineOption);
                    static const QRegularExpression sizeRe(QStringLiteral("^Page size:\\s+([\\d.]+) x ([\\d.]+)"), QRegularExpression::MultilineOption);
                    m_pages = pagesRe.match(out).captured(1).toInt();
                    const auto s = sizeRe.match(out);
                    const qreal w = s.captured(1).toDouble(), h = s.captured(2).toDouble();
                    m_ratio = w > 0 && h > 0 ? h / w : 1.414;
                }
                if (m_pages > 0) {
                    m_kind = QStringLiteral("pdf");
                    const int width = qMin(820, room.width());
                    size = QSize(width, qMin(room.height(), int(width * m_ratio) + 24));
                }
            } else if (type.inherits(QStringLiteral("text/plain")) || item.size() == 0) {
                QFile f(path);
                if (f.open(QIODevice::ReadOnly)) {
                    const QByteArray data = f.read(TextLimit);
                    m_text = QString::fromUtf8(data);
                    if (f.size() > TextLimit)
                        m_text += QStringLiteral("\n…");
                    m_kind = QStringLiteral("text");
                    size = QSize(720, qMin(room.height(), 760));
                }
            }
        }
        facts.removeAll(QString());
        m_facts = facts.join(QStringLiteral(" · "));
        Q_EMIT changed();
        return size.boundedTo(room);
    }

Q_SIGNALS:
    void changed();
    void closeMe();

private:
    QString m_kind, m_name, m_icon, m_facts, m_text, m_hex, m_language;
    QUrl m_url;
    int m_pages = 0;
    qreal m_ratio = 1.414;
    bool m_moving = false;
};

class QuickLook : public KOverlayIconPlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "org.aros.quicklook")
public:
    QuickLook()
    {
        if (QCoreApplication::applicationName() == QLatin1String("dolphin"))
            qApp->installEventFilter(this);
        m_follow.setSingleShot(true);
        m_follow.setInterval(70);
        connect(&m_follow, &QTimer::timeout, this, &QuickLook::refresh);
    }
    ~QuickLook() override
    {
        delete m_window;
    }
    QStringList getOverlays(const QUrl &) override
    {
        return {};
    }

protected:
    bool eventFilter(QObject *o, QEvent *e) override
    {
        switch (e->type()) {
        case QEvent::Show:
            if (o->inherits("DolphinView"))
                connect(o, SIGNAL(selectionChanged(KFileItemList)), this, SLOT(selected(KFileItemList)), Qt::UniqueConnection);
            break;
        case QEvent::ShortcutOverride:
        case QEvent::KeyPress:
            if (m_window && o == m_window)
                return e->type() == QEvent::KeyPress && windowKey(static_cast<QKeyEvent *>(e));
            if (auto w = qobject_cast<QWidget *>(o))
                return listKey(w, static_cast<QKeyEvent *>(e));
            break;
        case QEvent::Close:
            if (m_window && o == m_window)
                m_look->clear();
            break;
        default:
            break;
        }
        return false;
    }

private Q_SLOTS:
    void selected(const KFileItemList &items)
    {
        m_items[sender()] = items;
        if (!m_known.contains(sender())) {
            m_known << sender();
            connect(sender(), &QObject::destroyed, this, [this](QObject *gone) {
                m_items.remove(gone);
                m_known.remove(gone);
            });
        }
        if (m_window && m_window->isVisible() && sender() == m_view) {
            m_at = 0;
            m_follow.start();
        }
    }
    void refresh()
    {
        const KFileItemList items = m_items.value(m_view);
        if (!items.isEmpty())
            show(items.at(qBound(0, m_at, items.size() - 1)));
    }

private:
    static QWidget *above(QWidget *w, const char *name)
    {
        while (w && !w->inherits(name))
            w = w->parentWidget();
        return w;
    }

    bool listKey(QWidget *w, QKeyEvent *k)
    {
        if (!above(w, "KItemListContainer"))
            return false;
        const bool space = k->key() == Qt::Key_Space && !(k->modifiers() & ~Qt::KeypadModifier);
        if (!space) {
            if (k->type() == QEvent::KeyPress && !k->text().isEmpty() && k->text().at(0).isPrint())
                m_typed.start();      // someone is typing a name to jump to it, and names have spaces
            return false;
        }
        if (m_typed.isValid() && m_typed.elapsed() < 1200)
            return false;
        if (k->type() == QEvent::ShortcutOverride) {
            k->accept();
            return true;
        }
        if (k->isAutoRepeat())
            return true;
        QWidget *view = above(w, "DolphinView");
        if (!view)
            return false;
        const KFileItemList items = m_items.value(view);
        if (items.isEmpty())
            return true;
        m_view = view;
        m_list = w;
        m_at = 0;
        show(items.first());
        return true;
    }

    bool windowKey(QKeyEvent *k)
    {
        const int count = m_items.value(m_view).size();
        switch (k->key()) {
        case Qt::Key_Space:
            if (k->isAutoRepeat())
                return true;
            [[fallthrough]];
        case Qt::Key_Escape:
            m_window->close();
            return true;
        case Qt::Key_Return:
        case Qt::Key_Enter:
            m_look->open();
            return true;
        case Qt::Key_C:
            if (k->matches(QKeySequence::Copy) && !m_look->property("text").toString().isEmpty())
                return false;
            break;
        case Qt::Key_Left:
        case Qt::Key_Right:
        case Qt::Key_Up:
        case Qt::Key_Down:
            if (count > 1) {
                m_at = (m_at + (k->key() == Qt::Key_Left || k->key() == Qt::Key_Up ? count - 1 : 1)) % count;
                refresh();
            } else if (m_list) {
                QKeyEvent press(QEvent::KeyPress, k->key(), Qt::NoModifier), release(QEvent::KeyRelease, k->key(), Qt::NoModifier);
                QCoreApplication::sendEvent(m_list, &press);
                QCoreApplication::sendEvent(m_list, &release);
            }
            return true;
        }
        return false;
    }

    void show(const KFileItem &item)
    {
        if (!m_window) {
            m_look = new Look(this);
            m_window = new QQuickView;
            m_window->engine()->addImageProvider(QStringLiteral("pdf"), new PdfPages);
            m_window->rootContext()->setContextProperty(QStringLiteral("look"), m_look);
            m_window->setResizeMode(QQuickView::SizeRootObjectToView);
            m_window->setFlags(Qt::Dialog | Qt::CustomizeWindowHint | Qt::WindowCloseButtonHint | Qt::WindowTitleHint);
            m_window->setMinimumSize(QSize(280, 200));
            m_window->setSource(QUrl::fromLocalFile(QStringLiteral("/usr/share/ar-os/quicklook/Look.qml")));
            connect(m_look, &Look::closeMe, m_window, &QWindow::close);
        }
        QWidget *top = m_view->window();
        m_window->setTransientParent(top->windowHandle());
        const QRect free = top->screen()->availableGeometry();
        const QSize size = m_look->read(item, QSize(free.width() * 4 / 5, free.height() * 4 / 5 - 50));
        m_window->setTitle(item.text());
        const QPoint middle = m_window->isVisible() ? m_window->geometry().center() : top->frameGeometry().center();
        QRect r(QPoint(), size);
        r.moveCenter(middle);
        r.moveLeft(qBound(free.left(), r.left(), free.right() - r.width()));
        r.moveTop(qBound(free.top() + 34, r.top(), free.bottom() - r.height()));
        m_window->setGeometry(r);
        m_window->show();
        m_window->requestActivate();
    }

    QHash<QObject *, KFileItemList> m_items;
    QSet<QObject *> m_known;
    QPointer<QWidget> m_view, m_list;
    QPointer<QQuickView> m_window;
    Look *m_look = nullptr;
    QElapsedTimer m_typed;
    QTimer m_follow;
    int m_at = 0;
};

#include "quicklook.moc"
