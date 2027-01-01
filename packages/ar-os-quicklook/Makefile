# SPDX-License-Identifier: GPL-3.0-or-later
PKGS = Qt6Widgets Qt6Quick Qt6Qml
ARCH_LIB ?= $(shell dpkg-architecture -qDEB_HOST_MULTIARCH 2>/dev/null || echo x86_64-linux-gnu)
MOC = $(shell pkg-config --variable=libexecdir Qt6Core)/moc
KF = /usr/include/KF6
CXXFLAGS ?= -O2 -g
CPPFLAGS += $(shell pkg-config --cflags $(PKGS)) -I$(KF)/KIOCore -I$(KF)/KIO -I$(KF)/KCoreAddons -I$(KF)/KService -DQT_NO_CAST_FROM_ASCII

arquicklook.so: src/quicklook.cpp
	$(MOC) $(filter -I%,$(CPPFLAGS)) $< -o quicklook.moc
	$(CXX) -std=c++20 -fPIC -shared -fvisibility=hidden -Wall -Wextra $(CPPFLAGS) -I. $(CXXFLAGS) $< -o $@ $(LDFLAGS) $(shell pkg-config --libs $(PKGS)) -lKF6KIOCore -lKF6CoreAddons

install: arquicklook.so
	install -Dm644 arquicklook.so $(DESTDIR)/usr/lib/$(ARCH_LIB)/qt6/plugins/kf6/overlayicon/arquicklook.so
	install -Dm644 -t $(DESTDIR)/usr/share/ar-os/quicklook src/Look.qml src/Media.qml

clean:
	rm -f arquicklook.so quicklook.moc

.PHONY: install clean
