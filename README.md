# KennyDE artwork

The logo, icons, login badge and wallpapers of [KennyDE](https://github.com/kennydesktop/kennyde).

| | Installs to |
|---|---|
| Logo icon, 16-512 px | `/usr/share/icons/hicolor/<size>/apps/kennyde.png` |
| Login badge (Slick Greeter) | `/usr/share/slick-greeter/badges/kennyde.svg` |
| Wallpapers: Kenny Glow Denim (KennyDE's default), Kenny Glow, Kenny Gemstone | `/usr/share/backgrounds/kennyde/` |

```sh
make install        # PREFIX=/usr by default; DESTDIR for packaging
```

Arch: `packaging/arch/PKGBUILD`.

The Kenny Gemstone wallpaper (PNG, so the glow stays smooth) is drawn by `tools/gen_gemstone_wallpaper.py [WIDTHxHEIGHT]` from
`logo/kennyde-logo.png` and `logo/kennyde-wordmark.png`: a smooth, dithered glow on dark glass, with
a long fade to pure black for the dock.

## License

[CC BY-SA 4.0](LICENSE): share and adapt freely, with credit, under the same license.
See [CREDITS](CREDITS). (The KennyDE code is GPL-3.0-or-later, in its own repo.)

## Kenny Edge (font)

`fonts/kenny-edge/` holds **Kenny Edge**, KennyDE's futuristic display typeface (Regular and Bold) for
titles, window titles and special places: wide squared letters, a constant stroke, a big 45-degree
cut on the top-left and bottom-right corners, and stencil gaps where bars meet stems. Every letter is generated from a few rules in `tools/gen_kenny_edge.py` (stroke, corner cut,
cap and x-height), so changing a rule redraws the whole font. Installs to `/usr/share/fonts/kennyde/`.
Licensed under the SIL Open Font License 1.1 (`fonts/kenny-edge/OFL.txt`). Specimen: `fonts/kenny-edge/specimen.png`.
