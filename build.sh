#!/bin/sh
set -eu
cd "$(dirname "$0")"
pkg=adim-adim-gosterici
dir=$(mktemp -d)
mkdir -p "$dir/DEBIAN" "$dir/usr/bin" "$dir/usr/share/$pkg" "$dir/usr/share/applications"
chmod 755 "$dir"
cp gui.py capture.py report.py "$dir/usr/share/$pkg/"
printf '%s\n' '#!/bin/sh' 'exec /usr/bin/python3 -B /usr/share/adim-adim-gosterici/gui.py' > "$dir/usr/bin/$pkg"
chmod 755 "$dir/usr/bin/$pkg"
printf '%s\n' '[Desktop Entry]' 'Type=Application' 'Name=Adım Adım Gösterici' 'Comment=Tıklamaları resimli Türkçe kılavuza dönüştürün' 'Icon=camera-photo' 'Exec=adim-adim-gosterici' 'Terminal=false' 'Categories=Utility;Documentation;' > "$dir/usr/share/applications/$pkg.desktop"
printf '%s\n' 'Package: adim-adim-gosterici' 'Version: 1.0.0' 'Architecture: all' 'Section: utils' 'Priority: optional' 'Maintainer: Adım Adım Gösterici <local@localhost>' 'Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0, gir1.2-atspi-2.0, at-spi2-core, python3-xlib, python3-pil, python3-cairo, fonts-dejavu-core' 'Description: X11 için resimli Türkçe adım kaydedici' > "$dir/DEBIAN/control"
dpkg-deb --root-owner-group --build "$dir" ./adim-adim-gosterici_1.0.0_all.deb
