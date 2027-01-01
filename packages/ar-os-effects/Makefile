# SPDX-License-Identifier: GPL-3.0-or-later
PKGS = Qt6Gui Qt6DBus epoxy
ARCH_LIB ?= $(shell dpkg-architecture -qDEB_HOST_MULTIARCH 2>/dev/null || echo x86_64-linux-gnu)
MOC = $(shell pkg-config --variable=libexecdir Qt6Core)/moc
KF = /usr/include/KF6
CXXFLAGS ?= -O2 -g
CPPFLAGS += $(shell pkg-config --cflags $(PKGS)) -I/usr/include/kwin -I$(KF)/KCoreAddons -I$(KF)/KConfigCore -I$(KF)/KConfig

all: aros_corners.so aros_glass.so

aros_%.so: src/%.cpp src/%.json
	$(MOC) $(filter -I%,$(CPPFLAGS)) $< -o $*.moc
	$(CXX) -std=c++20 -fPIC -shared -fvisibility=hidden -Wall -Wextra $(CPPFLAGS) -I. $(CXXFLAGS) $< -o $@ $(LDFLAGS) $(shell pkg-config --libs $(PKGS)) -lkwin -lKF6CoreAddons

install: all
	install -Dm644 -t $(DESTDIR)/usr/lib/$(ARCH_LIB)/qt6/plugins/kwin/effects/plugins aros_corners.so aros_glass.so

clean:
	rm -f aros_corners.so aros_glass.so corners.moc glass.moc

.PHONY: all install clean
