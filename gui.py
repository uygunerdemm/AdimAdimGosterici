#!/usr/bin/python3
import os
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib
from capture import Recorder
from report import save

NAME = "Adım Adım Gösterici"

def image(data, width, height):
    loader = GdkPixbuf.PixbufLoader.new()
    def size(source, w, h):
        scale = min(width/w, height/h, 1)
        source.set_size(max(1, int(w*scale)), max(1, int(h*scale)))
    loader.connect("size-prepared", size)
    loader.write(data)
    loader.close()
    return loader.get_pixbuf()

class Window(Gtk.Window):
    def __init__(self):
        super().__init__(title=NAME)
        self.set_default_size(840, 510)
        self.set_icon_name("camera-photo")
        self.steps = []
        self.deleted, self.restored = [], []
        self.connect("key-press-event", self.shortcut)
        self.active = self.paused = self.dirty = self.loading = False
        self.rec = Recorder(self.on_step, self.on_error)
        self.connect("delete-event", self.close_check)
        self.connect("destroy", lambda *_: Gtk.main_quit() if Gtk.main_level() else None)
        css = Gtk.CssProvider()
        css.load_from_data(b"""
        #app button { padding: 7px 12px; border-radius: 7px; }
        #app entry { padding: 5px 9px; }
        #app #title { font-size: 17px; font-weight: bold; }
        #app #preview { background-color: #182536; border-radius: 9px; }
        #app #state { font-weight: bold; }
        #app row { padding: 8px; border-radius: 5px; }
        """)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 600)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=16)
        root.set_name("app")
        self.add(root)
        bar = Gtk.Box(spacing=7)
        root.pack_start(bar, False, False, 0)
        def button(parent, text, action, style=None):
            b = Gtk.Button(label=text)
            if style:
                b.get_style_context().add_class(style)
            b.connect("clicked", action)
            parent.pack_start(b, False, False, 0)
            return b
        self.start = button(bar, "Kaydı başlat", self.begin, "suggested-action")
        self.pause = button(bar, "Duraklat", self.suspend)
        self.stop = button(bar, "Bitir", self.finish)
        self.state = Gtk.Label(xalign=.5)
        self.state.set_name("state")
        bar.pack_start(self.state, True, True, 0)
        self.new = button(bar, "Yeni", self.reset)
        self.format = Gtk.ComboBoxText()
        for ext in ("HTML", "PDF", "PNG"):
            self.format.append_text(ext)
        self.format.set_active(0)
        self.format.set_tooltip_text("PNG tüm adımları tek uzun görselde birleştirir.")
        bar.pack_start(self.format, False, False, 0)
        self.export = button(bar, "Kaydet", self.choose, "suggested-action")
        self.title_field = Gtk.Entry(text="Uygulama kılavuzu", placeholder_text="Kılavuz başlığı")
        self.title_field.set_name("title")
        self.title_field.connect("changed", self.title_changed)
        root.pack_start(self.title_field, False, False, 0)
        body = Gtk.Box(spacing=14)
        root.pack_start(body, True, True, 0)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.rows = Gtk.ListBox()
        self.rows.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.rows.connect("row-selected", self.select)
        scroll.add(self.rows)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        body.pack_start(left, False, False, 0)
        left.pack_start(scroll, True, True, 0)
        self.rows.connect("button-press-event", self.context_menu)
        self.remove = button(left, "Adımı sil", self.delete)
        history = Gtk.Box(spacing=5, homogeneous=True)
        left.pack_start(history, False, False, 0)
        self.undo = button(history, "Geri al", self.undo_delete)
        self.redo = button(history, "İleri al", self.redo_delete)
        self.undo.set_tooltip_text("Silme işlemini geri al (Ctrl+Z)")
        self.redo.set_tooltip_text("Silme işlemini yinele (Ctrl+Y)")
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        body.pack_start(right, True, True, 0)
        self.stage = Gtk.Box()
        self.stage.set_name("preview")
        self.stage.set_size_request(340, 180)
        right.pack_start(self.stage, True, True, 0)
        self.preview = Gtk.Image()
        self.preview.set_size_request(1, 1)
        self.stage.pack_start(self.preview, True, True, 0)
        self.stage.connect("size-allocate", self.resize_preview)
        edit = Gtk.Box(spacing=8)
        right.pack_start(edit, False, False, 0)
        self.entry = Gtk.Entry(placeholder_text="Adım açıklamasını düzenleyin")
        self.entry.connect("changed", self.change)
        edit.pack_start(self.entry, True, True, 0)
        notice = Gtk.Label(label="Yazı yazarken alınan ekran görüntülerinde hassas bilgiler görünebilir. Parola girmeden önce kaydı duraklatın. Paylaşmadan önce görüntüleri kontrol edin.", xalign=0, wrap=True)
        notice.set_max_width_chars(80)
        root.pack_start(notice, False, False, 0)
        self.dialog_open = False
        self.update()
        self.select(None, None)

    def update(self):
        count = len(self.steps)
        ongoing = self.active or self.paused
        self.start.set_sensitive(not ongoing)
        self.start.set_label("Adım ekle" if count else "Kaydı başlat")
        self.pause.set_sensitive(ongoing)
        self.pause.set_label("Devam et" if self.paused else "Duraklat")
        self.stop.set_sensitive(ongoing)
        self.new.set_sensitive(not ongoing and bool(count or self.deleted))
        self.undo.set_sensitive(not self.active and bool(self.deleted))
        self.redo.set_sensitive(not self.active and bool(self.restored))
        self.export.set_sensitive(not ongoing and bool(count))
        self.remove.set_sensitive(not self.active and self.rows.get_selected_row() is not None)
        status = "● Kayıtta" if self.active else "Duraklatıldı" if self.paused else "Hazır"
        self.state.set_text(f"{status}  ·  {count} adım")
        self.set_title(("Kayıtta · " if self.active else "") + ("* " if self.dirty else "") + NAME)

    def begin(self, *_):
        if os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland" or "X11" not in type(Gdk.Display.get_default()).__name__:
            self.message("Kayıt için X11 oturumunda açın.")
            return
        self.active, self.paused = True, False
        self.update()
        try:
            self.rec.start()
            if self.active:
                self.iconify()
        except Exception as exc:
            self.on_error(str(exc))

    def suspend(self, *_):
        if self.paused:
            self.begin()
        else:
            self.finish()
            self.paused = True
            self.update()

    def finish(self, *_):
        running = self.active
        self.active = self.paused = False
        if running:
            self.rec.stop()
        self.update()

    def message(self, text):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.WARNING,
                                   buttons=Gtk.ButtonsType.OK, text=str(text))
        dialog.connect("response", lambda d, *_: d.destroy())
        dialog.show_all()

    def on_error(self, message):
        self.finish()
        self.present()
        self.message(message)

    def on_step(self, text, png):
        self.restored.clear()
        self.insert_step(len(self.steps), text, png)

    def insert_step(self, i, text, png):
        thumb = Gtk.Image.new_from_pixbuf(image(png, 110, 62))
        self.steps.insert(i, (text, png))
        self.dirty = True
        row = Gtk.ListBoxRow()
        box = Gtk.Box(spacing=8)
        row.number = Gtk.Label(label=str(len(self.steps)), width_chars=3)
        box.add(row.number)
        box.add(thumb)
        row.add(box)
        self.rows.insert(row, i)
        for j, r in enumerate(self.rows.get_children(), 1):
            r.number.set_text(str(j))
        row.show_all()
        self.rows.select_row(row)
        self.update()

    def resize_preview(self, widget, size):
        row = self.rows.get_selected_row()
        if row is None or size.width < 20 or size.height < 20:
            return
        idx = row.get_index()
        if 0 <= idx < len(self.steps):
            png = self.steps[idx][1]
            key = (id(png), size.width, size.height)
            if key != getattr(self, "key", None):
                self.preview.set_from_pixbuf(image(png, size.width-16, size.height-16))
                self.key = key

    def select(self, _, row):
        self.loading = True
        self.entry.set_sensitive(row is not None)
        self.key = None
        if row is None:
            self.entry.set_text("")
            self.preview.set_from_icon_name("camera-photo", Gtk.IconSize.DIALOG)
        else:
            self.entry.set_text(self.steps[row.get_index()][0])
            self.resize_preview(self.stage, self.stage.get_allocation())
        self.loading = False
        self.update()

    def title_changed(self, *_):
        if self.steps:
            self.dirty = True
            self.update()

    def change(self, entry):
        row = self.rows.get_selected_row()
        if not self.loading and row is not None:
            i = row.get_index()
            self.steps[i] = (entry.get_text(), self.steps[i][1])
            self.dirty = True
            self.update()

    def shortcut(self, win, event):
        if isinstance(self.get_focus(), Gtk.Entry) or self.active:
            return False
        if event.state & Gtk.accelerator_get_default_mod_mask() == Gdk.ModifierType.CONTROL_MASK:
            for key, button in ((Gdk.KEY_z, self.undo), (Gdk.KEY_y, self.redo)):
                if event.keyval == key and button.get_sensitive():
                    button.clicked()
                    return True
        return False

    def context_menu(self, rows, event):
        if event.button != 3 or self.active:
            return False
        row = rows.get_row_at_y(int(event.y))
        if row is None:
            return False
        rows.select_row(row)
        self.menu = Gtk.Menu()
        item = Gtk.MenuItem(label="Adımı sil")
        item.connect("activate", self.delete)
        self.menu.append(item)
        self.menu.show_all()
        self.menu.popup_at_pointer(event)
        return True

    def undo_delete(self, *_):
        if self.deleted and not self.active:
            i, step = self.deleted.pop()
            self.restored.append(i)
            self.insert_step(i, *step)

    def redo_delete(self, *_):
        if self.restored and not self.active:
            self.drop_step(self.restored.pop())

    def delete(self, *_):
        row = self.rows.get_selected_row()
        if row is not None and not self.active:
            self.restored.clear()
            self.drop_step(row.get_index())

    def drop_step(self, i):
        row = self.rows.get_row_at_index(i)
        self.deleted.append((i, self.steps[i]))
        self.rows.unselect_all()
        self.rows.remove(row)
        self.steps.pop(i)
        for j, r in enumerate(self.rows.get_children(), 1):
            r.number.set_text(str(j))
        if self.steps:
            self.rows.select_row(self.rows.get_row_at_index(min(i, len(self.steps)-1)))
        self.dirty = True
        self.update()

    def choose(self, *_):
        fmt = self.format.get_active_text()
        ext = "."+fmt.lower()
        dialog = Gtk.FileChooserDialog(title=fmt+" kılavuzunu kaydet", transient_for=self, modal=True,
                                       action=Gtk.FileChooserAction.SAVE)
        dialog.add_buttons("Vazgeç", Gtk.ResponseType.CANCEL, "Kaydet", Gtk.ResponseType.OK)
        dialog.set_current_name("kilavuz"+ext)
        dialog.set_do_overwrite_confirmation(True)
        def response(d, result):
            if result == Gtk.ResponseType.OK:
                path = d.get_filename()
                if not path.lower().endswith(ext):
                    d.set_current_name(os.path.basename(path)+ext)
                    return
                try:
                    save(path, self.title_field.get_text().strip() or "Kılavuz", list(self.steps))
                except Exception as exc:
                    d.destroy()
                    self.message(exc)
                    return
                self.dirty = False
                self.update()
                self.state.set_text("Kaydedildi")
            d.destroy()
        dialog.connect("response", response)
        dialog.show_all()

    def confirm(self, action):
        self.finish()
        if not self.dirty:
            action()
            return
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                   text="Kaydedilmemiş adımlar silinsin mi?")
        dialog.add_buttons("Vazgeç", Gtk.ResponseType.CANCEL, "Kaydetmeden devam et", Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.CANCEL)
        def answer(d, result):
            d.destroy()
            if result == Gtk.ResponseType.OK:
                action()
        dialog.connect("response", answer)
        dialog.show_all()

    def reset(self, *_):
        def clear():
            self.rows.unselect_all()
            for row in self.rows.get_children():
                self.rows.remove(row)
            self.steps.clear()
            self.deleted.clear()
            self.restored.clear()
            self.title_field.set_text("Uygulama kılavuzu")
            self.dirty = False
            self.update()
        self.confirm(clear)

    def close_check(self, *_):
        self.confirm(self.destroy)
        return True

if __name__ == "__main__":
    window = Window()
    window.show_all()
    Gtk.main()
