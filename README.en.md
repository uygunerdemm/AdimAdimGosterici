# Adım Adım Gösterici

🇹🇷 [Türkçe](README.md) | 🇬🇧 **English**

Version 1.0.0 · [GPL-3.0-only](LICENSE)

## 📥 Download and Installation

[![Download DEB Package](https://img.shields.io/badge/Download_DEB_Package-v1.0.0-2ea44f?style=for-the-badge&logo=debian&logoColor=white)](https://github.com/uygunerdemm/AdimAdimGosterici/releases/download/v1.0.0/adim-adim-gosterici_1.0.0_all.deb)

**[adim-adim-gosterici_1.0.0_all.deb](https://github.com/uygunerdemm/AdimAdimGosterici/releases/download/v1.0.0/adim-adim-gosterici_1.0.0_all.deb)**

Installation package for Pardus ETAP and Debian.

Double-click the downloaded `.deb` file to install it using your graphical package manager, if available.

[View all releases](https://github.com/uygunerdemm/AdimAdimGosterici/releases)

---

![Adım Adım Gösterici with a five-step guide. The selected step shows a click on the ETAPDF page counter and the keypad it opens.](docs/adim-adim-gosterici-1.0.0.png)

## About Adım Adım Gösterici

Adım Adım Gösterici is an open-source Linux application with a Turkish user interface that automatically turns computer activities into illustrated step-by-step user guides. It captures screenshots and generates instructions as you perform a task, allowing you to review, edit, and export the resulting guide.

## Features

- Separate left- and right-click recording, visual click markers, and automatic close-up views.
- Recognition of clicked interface elements whenever available through AT-SPI accessibility information, with automatic Turkish step descriptions.
- Side-by-side views of a click and an eligible newly opened window when detected.
- Keyboard activity detection and a screenshot of the active window after approximately 800 ms without a key press. Key values are not recorded.
- Automatic minimization at the start of recording; pause, resume, and stop controls.
- Editing guide titles and step descriptions, deleting steps, and undoing or redoing deletions.
- Self-contained HTML, PDF (two steps per page), and PNG (one long image) exports.
- Local guide generation without an internet connection, cloud service, or AI service.

## System requirements

The target environment is **Pardus ETAP 25.2 / Debian 13, Cinnamon, X11**. Wayland is not supported. The application uses:

- Python 3.10 or later
- GTK 3 and PyGObject
- AT-SPI accessibility infrastructure
- X11 RECORD extension and python3-xlib
- Pillow, Cairo, and DejaVu fonts

The Debian package declares architecture `all`. Extensive testing across processor architectures has not been completed.

## Installation

Download the DEB package using the link above. On Pardus or a Debian-based system, open a terminal in the directory containing the downloaded package and run:

```bash
sudo apt install ./adim-adim-gosterici_1.0.0_all.deb
```

APT installs the required dependencies from the configured package repositories. An internet connection may be needed during installation if dependencies are not already installed.

Launch **Adım Adım Gösterici** from the application menu or run:

```bash
adim-adim-gosterici
```

## Usage

The application's interface and automatic step descriptions are in Turkish.

1. Close windows containing sensitive information and prevent notifications from appearing on the screen.
2. Click **Kaydı başlat** (Start recording) and wait for the application to minimize automatically.
3. Perform the actions you want to turn into a guide.
4. When necessary, reopen the application from the taskbar and click **Duraklat** (Pause) or **Devam et** (Resume). Click **Bitir** (Finish) when recording is complete.
5. Review and edit the guide title and step descriptions. Remove unnecessary steps using **Adımı sil** (Delete step) or the step list's right-click menu. Outside text fields, Ctrl+Z and Ctrl+Y undo and redo step deletions.
6. Choose HTML, PDF, or PNG and click **Kaydet** (Save) to export the guide.

After finishing a recording, you can append more steps by selecting **Adım ekle** (Add steps).

## Privacy and personal data

While recording, the application monitors mouse and keyboard activity in the X11 session. Keyboard packets are discarded without decoding key values. However, on-screen text, accessible element names, notifications, and other personal or confidential information may appear in screenshots or step descriptions.

- Pause recording before entering passwords or other sensitive information.
- Sensitive content in screenshots is not automatically redacted.
- Recorded steps are kept in memory while the application is open. Exported reports are not encrypted.
- Before sharing a guide, check all screenshots and descriptions and remove sensitive steps as necessary.
- Record only screens where recording is permitted and respect other people's privacy.

## Build from source

Download the source code or clone the repository with Git:

```bash
git clone https://github.com/uygunerdemm/AdimAdimGosterici.git
cd AdimAdimGosterici
```

In a Debian-based environment with `dpkg-deb` available, run the following command from the source directory:

```bash
sh build.sh
```

The output package is `adim-adim-gosterici_1.0.0_all.deb`.

To run directly from source, install the required runtime dependencies, then use:

```bash
/usr/bin/python3 gui.py
```

## Known limitations and test status

- Element recognition depends on the accessibility information exposed by the application. Some elements may be unnamed or misidentified.
- Windows without a reported process ID (PID) may be skipped. Windows that open after a delay and changes within applications may not always be detected.
- Double-clicks may be recorded as two separate steps.
- If a single PNG export exceeds 32,767 pixels in height, use HTML or PDF instead.
- During development of version 0.3.0, Nemo interactions, terminal keyboard activity, deletion history, exports, and an APT upgrade simulation were tested in a virtual X11 environment. Version 1.0.0 is the first public release; its DEB data archive is byte-identical to version 0.3.0, and the package control information is unchanged except for the version field. Separate runtime testing of 1.0.0 has not been performed.
- End-to-end use on a physical Cinnamon/X11 device, multiple monitors, fractional scaling, touchscreens, and extensive compatibility across different applications have not been verified.

## Feedback

Report bugs and suggest improvements via [GitHub Issues](https://github.com/uygunerdemm/AdimAdimGosterici/issues). Please include the operating system, session type, application version, and steps to reproduce the issue. Do not share screenshots containing personal or confidential information.

See [CHANGELOG.md](CHANGELOG.md) for the version history.

## Developer and license

GNU General Public License, version 3 only (GPL-3.0-only). The license text is included with the source code in [LICENSE](LICENSE).

**Developer:** [Erdem Uygun](https://github.com/uygunerdemm)

Developed with AI assistance.
