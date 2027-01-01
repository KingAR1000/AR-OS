# Built from gen/ and the pictures in src/wallpapers.
SHARE ?= build/share
WALL_SCALE ?= 1

all:
	mkdir -p $(SHARE)/icons $(SHARE)/ar-os/layouts
	python3 -B gen/icons.py $(SHARE)/icons
	python3 -B gen/shell.py $(SHARE)
	python3 -B gen/kvantum.py $(SHARE)
	python3 -B gen/wallpaper.py $(SHARE)/wallpapers $(WALL_SCALE)
	python3 -B gen/lookandfeel.py $(SHARE) src
	python3 -B gen/raster.py $(SHARE)
	cp src/sddm/* $(SHARE)/sddm/themes/ar-os/
	cp src/plymouth/* $(SHARE)/plymouth/themes/ar-os/
	cp src/grub/* $(SHARE)/grub/themes/ar-os/
	mkdir -p $(SHARE)/kwin/effects/aros_corners
	cp -r src/corners/. $(SHARE)/kwin/effects/aros_corners/
	cp src/layout-ar.js src/layout-classic.js $(SHARE)/ar-os/layouts/

.PHONY: all
