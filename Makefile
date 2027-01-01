PREFIX  ?= /usr
DESTDIR ?=
ICON_SIZES = 16 22 24 32 48 64 128 256 512

all:

install:
	install -Dm644 VERSION $(DESTDIR)$(PREFIX)/share/kennyde/versions/kennyde-artwork
	for s in $(ICON_SIZES); do \
		install -Dm644 icons/hicolor/$${s}x$${s}/apps/kennyde.png \
			"$(DESTDIR)$(PREFIX)/share/icons/hicolor/$${s}x$${s}/apps/kennyde.png"; \
	done
	install -Dm644 slick-greeter/badges/kennyde.svg "$(DESTDIR)$(PREFIX)/share/slick-greeter/badges/kennyde.svg"
	install -d "$(DESTDIR)$(PREFIX)/share/backgrounds/kennyde"
	install -m644 backgrounds/*.jpg backgrounds/*.png "$(DESTDIR)$(PREFIX)/share/backgrounds/kennyde/"
	install -d "$(DESTDIR)$(PREFIX)/share/fonts/kennyde"
	install -m644 fonts/kenny-edge/*.ttf "$(DESTDIR)$(PREFIX)/share/fonts/kennyde/"
	install -m644 fonts/kenny-sans/*.ttf "$(DESTDIR)$(PREFIX)/share/fonts/kennyde/"

uninstall:
	rm -f $(DESTDIR)$(PREFIX)/share/kennyde/versions/kennyde-artwork
	for s in $(ICON_SIZES); do rm -f "$(DESTDIR)$(PREFIX)/share/icons/hicolor/$${s}x$${s}/apps/kennyde.png"; done
	rm -f "$(DESTDIR)$(PREFIX)/share/slick-greeter/badges/kennyde.svg"
	rm -rf "$(DESTDIR)$(PREFIX)/share/backgrounds/kennyde"
	rm -rf "$(DESTDIR)$(PREFIX)/share/fonts/kennyde"

.PHONY: all install uninstall
