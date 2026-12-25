"""X11 mouse and keyboard activity (no key values). Accessibility queries stay on GTK's thread."""
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi as A, GLib
from Xlib import X, display
from Xlib.ext import record
from Xlib.protocol import rq
from PIL import Image, ImageDraw, ImageFont
import os, io, threading, time

SCREEN = A.CoordType.SCREEN
NEMO = ("nemo", "nemo-desktop")
ROLES = {"menu item":"seçeneğine", "check menu item":"seçeneğine",
         "radio menu item":"seçeneğine", "menu":"menüsüne", "push button":"düğmesine",
         "button":"düğmesine", "toggle button":"düğmesine", "check box":"kutusuna",
         "radio button":"seçeneğine", "page tab":"sekmesine", "link":"bağlantısına"}

def target(d):
    w = d.screen().root.query_pointer().child
    pid, name, wid = None, "", 0
    atom = d.intern_atom("_NET_WM_PID")
    while w:
        c = w.get_wm_class()
        p = w.get_full_property(atom, X.AnyPropertyType)
        if p is not None and len(p.value):
            pid, wid = int(p.value[0]), w.id
        if c:
            name = c[0].lower()
        w = w.query_pointer().child
    return pid, name, wid

def children(o, limit=80):
    for i in range(min(limit, o.get_child_count())):
        child = o.get_child_at_index(i)
        if child:
            yield child

def within(o,x,y):
    try:
        r = o.get_extents(SCREEN)
        return r.x <= x < r.x+r.width and r.y <= y < r.y+r.height
    except GLib.Error:
        return False

def find_app(pid):
    if not pid:
        return
    for a in children(A.get_desktop(0), 400):
        try:
            if a.get_process_id() == pid:
                return a
        except GLib.Error:
            continue

def hit(app,x,y,nemo):
    if not app:
        return
    windows = [w for w in children(app) if within(w,x,y)]
    windows.sort(key=lambda w:w.get_extents(SCREEN).width*w.get_extents(SCREEN).height)
    for w in windows:
        obj, best = w, None
        for _ in range(25):
            role = obj.get_role_name()
            if role in ROLES or (nemo and role in ("table cell","icon","list item")):
                name = obj.get_name()
                if name and len(name)<=180 and "\n" not in name:
                    best = (name, ROLES.get(role,"öğesine"))
            try:
                new = obj.get_accessible_at_point(x,y,SCREEN)
            except GLib.Error:
                break
            if not new or new==obj:
                break
            obj = new
        if best:
            return best
        if w.get_role_name() in ("window","popup menu","menu"):
            break

def selection(app,x,y):
    # Nemo icons expose a selection on the enclosing pane, but no coordinates.
    todo = [w for w in children(app) if within(w,x,y)]
    panes = []
    for _ in range(220):
        if not todo:
            break
        o = todo.pop()
        role = o.get_role_name()
        if role=="layered pane":
            if within(o,x,y) and o.get_state_set().contains(A.StateType.SHOWING):
                panes.append(o)
        elif role not in ("menu","menu bar","tool bar","table","tree table","icon","text","menu item"):
            todo.extend(children(o,40))
    if len(panes)==1 and panes[0].get_n_selected_children()==1:
        item=panes[0].get_selected_child(0)
        if item and item.get_name():
            return item.get_name(),"öğesine"

def bounds(root,w):
    g=w.get_geometry()
    pos=root.translate_coords(w,0,0)
    return pos.x,pos.y,g.width,g.height

def region(width,height,x,y,box=None):
    # A movable quarter of the screen. Shift only enough to include
    # a nearby menu with a margin, without changing magnification.
    def axis(size,point,start,length):
        span=max(1,size//2)
        pos=point-span//2
        if 0<length<=span and start<=point<start+length:
            margin=min(24,(span-length)//2)
            pos=max(start+length+margin-span,min(pos,start-margin))
        return max(0,min(size-span,pos)),span
    l,t,bw,bh=box or (0,0,0,0)
    left,w=axis(width,x,l,bw)
    top,h=axis(height,y,t,bh)
    return left,top,w,h

def grab(root,rect):
    l,t,w,h=rect
    raw=root.get_image(l,t,w,h,X.ZPixmap,0xffffffff)
    return Image.frombytes("RGB",(w,h),raw.data,"raw","BGRX")

def windows(d):
    root=d.screen().root
    ids={w.id for w in root.query_tree().children}
    prop=root.get_full_property(d.intern_atom("_NET_CLIENT_LIST"),X.AnyPropertyType)
    if prop is not None:
        ids.update(prop.value)
    return ids

def opened(d,pid,prior):
    # Only new, mapped windows belonging to the same process.
    root=d.screen().root
    geo=root.get_geometry()
    for wid in windows(d)-prior:
        try:
            w=d.create_resource_object("window",int(wid))
            if w.get_attributes().map_state!=X.IsViewable:
                continue
            owner=w.get_full_property(d.intern_atom("_NET_WM_PID"),X.AnyPropertyType)
            if owner is None or owner.value[0]!=pid:
                continue
            l,t,bw,bh=bounds(root,w)
            if 80<=bw<=900 and 55<=bh<=850 and l>=0 and t>=0 and l+bw<=geo.width and t+bh<=geo.height:
                return grab(root,region(geo.width,geo.height,l+bw//2,t+bh//2,(l,t,bw,bh)))
        except Exception:
            continue

def picture(im,x,y,button,result=None):
    navy,accent="#092541","#44e1d5"
    out=Image.new("RGB",(1200,640),"#e8eef4")
    def fit(src,left,wide):
        scale=min(wide/src.width,640/src.height)
        size=(round(src.width*scale),round(src.height*scale))
        ox,oy=left+(wide-size[0])//2,(640-size[1])//2
        out.paste(src.resize(size,Image.Resampling.LANCZOS),(ox,oy))
        return ox,oy,scale
    wide=1200 if result is None else 640
    ox,oy,scale=fit(im,0,wide)
    x,y=ox+round(x*scale),oy+round(y*scale)
    if result:
        fit(result,656,544)
    d=ImageDraw.Draw(out)
    # Open corners keep the object and its caption readable.
    for dx in (-1,1):
        for dy in (-1,1):
            cx,cy=x+dx*62,y+dy*34
            coords=[(cx-21*dx,cy),(cx,cy),(cx,cy-17*dy)]
            for color,size in ((navy,11),("white",7),(accent,4)):
                d.line(coords,fill=color,width=size,joint="curve")
    direction=1 if y<90 else -1
    for size,col in [(21,navy),(16,"white"),(12,accent)]:
        v=y+direction*(22+21-size)
        d.polygon([(x,v),(x-size,v+direction*size),(x+size,v+direction*size)],fill=col)
    # Position the mouse key label in the corner opposite the click.
    left,top=(24 if x>wide//2 else wide-248),(22 if y>320 else 550)
    d.rounded_rectangle((left,top,left+224,top+66),radius=18,fill=navy,outline="white",width=3)
    mx,my=left+19,top+11
    d.rounded_rectangle((mx,my,mx+32,my+44),radius=14,outline="white",width=2)
    k=mx+(17 if button==3 else 2)
    d.rounded_rectangle((k,my+3,k+13,my+19),radius=5,fill=accent)
    d.line((mx,my+21,mx+32,my+21),fill="white",width=2)
    f=ImageFont.truetype("DejaVuSans-Bold.ttf",26)
    d.text((left+65,top+32),"Sağ tık" if button==3 else "Sol tık",font=f,anchor="lm",fill="white")
    buf=io.BytesIO()
    out.save(buf,format="PNG",compress_level=2)
    return buf.getvalue()

class Recorder:
    def __init__(self,on_step,on_error):
        self.step,self.error=on_step,on_error
        self.session=None
        A.init()
        A.set_timeout(120,300)

    def start(self):
        if self.session:
            return
        if os.environ.get("XDG_SESSION_TYPE")=="wayland":
            raise RuntimeError("Bu sürüm X11 oturumu gerektirir.")
        d=display.Display()
        if not d.has_extension("RECORD"):
            d.close()
            raise RuntimeError("X11 RECORD uzantısı bulunamadı.")
        rec=display.Display()
        ctx=rec.record_create_context(0,[record.AllClients],[dict(
            core_requests=(0,0),core_replies=(0,0),ext_requests=(0,0,0,0),
            ext_replies=(0,0,0,0),delivered_events=(0,0),
            device_events=(X.KeyPress,X.ButtonPress),errors=(0,0),
            client_started=False,client_died=False)])
        rec.sync()
        token=object()
        self.session=(token,d,ctx)
        self.pending=[]
        self.timer=0
        self.hover=None
        GLib.timeout_add(120,self.probe,token)
        threading.Thread(target=self.watch,args=(token,rec,ctx),daemon=True).start()

    def probe(self,token):
        if not self.session or token!=self.session[0]:
            return False
        try:
            d=self.session[1]
            p=d.screen().root.query_pointer()
            pid,name,wid=target(d)
            self.hover=None
            if name in NEMO and pid:
                obj=hit(find_app(pid),p.root_x,p.root_y,True)
                if obj:
                    self.hover=(pid,p.root_x,p.root_y,obj,time.monotonic())
        except Exception:
            self.hover=None
        return True

    def focus(self,d):
        root=d.screen().root
        prop=root.get_full_property(d.intern_atom("_NET_ACTIVE_WINDOW"),X.AnyPropertyType)
        if prop is None or not prop.value[0]:
            return None
        w=d.create_resource_object("window",int(prop.value[0]))
        pid=w.get_full_property(d.intern_atom("_NET_WM_PID"),X.AnyPropertyType)
        if pid is None or pid.value[0]==os.getpid():
            return None
        return w,int(pid.value[0])

    def cancel_timer(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer=0

    def activity(self,token):
        if not self.session or self.session[0]!=token:
            return
        self.cancel_timer()
        try:
            focus=self.focus(self.session[1])
            if focus:
                self.timer=GLib.timeout_add(800,self.keyboard_frame,token,focus)
        except Exception:
            pass

    def keyboard_frame(self,token,focus):
        self.timer=0
        if not self.session or self.session[0]!=token:
            return
        d=self.session[1]
        try:
            if self.focus(d)!=focus:
                return
            w,pid=focus
            root=d.screen().root
            l,t,width,height=bounds(root,w)
            g=root.get_geometry()
            x,y=l+width//2,t+height//2
            app=find_app(pid)
            todo=list(children(app)) if app else []
            for _ in range(140):
                if not todo:
                    break
                node=todo.pop()
                if not node.get_state_set().contains(A.StateType.SHOWING):
                    continue
                role=node.get_role_name()
                if role=="password text":
                    return
                if node.get_state_set().contains(A.StateType.FOCUSED):
                    rect=node.get_extents(SCREEN)
                    if rect.width>0 and rect.height>0:
                        x,y=rect.x+rect.width//2,rect.y+rect.height//2
                    try:
                        pos=node.get_character_extents(node.get_caret_offset(),SCREEN)
                        if l<=pos.x<l+width and t<=pos.y<t+height:
                            x,y=pos.x,pos.y
                    except Exception:
                        pass
                if role not in ("terminal","table","tree table","list","layered pane"):
                    todo.extend(children(node,20))
            if self.focus(d)!=focus:
                return
            ox,oy,bw,bh=region(g.width,g.height,x,y,(l,t,width,height))
            left,top=max(ox,l),max(oy,t)
            right,bottom=min(ox+bw,l+width),min(oy+bh,t+height)
            if right<=left or bottom<=top:
                return
            im=Image.new("RGB",(bw,bh),"#e8eef4")
            im.paste(grab(root,(left,top,right-left,bottom-top)),(left-ox,top-oy))
            im.thumbnail((1200,900))
            out=io.BytesIO()
            im.save(out,"PNG")
        except Exception:
            return
        self.step("Etkin pencerede klavyeyle işlem yapın.",out.getvalue())

    def watch(self,token,rec,ctx):
        d=display.Display()
        root=d.screen().root
        def events(reply):
            if reply.category!=record.FromServer or reply.client_swapped:
                return
            data=reply.data
            while data:
                # Discard the complete keyboard packet before parsing its payload.
                if data[0] in (X.KeyPress,X.KeyRelease):
                    if data[0]==X.KeyPress:
                        GLib.idle_add(self.activity,token)
                    data=data[32:]
                    continue
                e,data=rq.EventField(None).parse_binary_value(data,rec.display,None,None)
                if e.type!=X.ButtonPress or e.detail not in (1,3):
                    continue
                pid,name,wid=target(d)
                if pid==os.getpid() or not pid:
                    continue
                x,y=e.root_x,e.root_y
                geo=root.get_geometry()
                prior=windows(d)
                try:
                    box=bounds(root,d.create_resource_object("window",wid))
                except Exception:
                    box=None
                ox,oy,w,h=region(geo.width,geo.height,x,y,box)
                im=grab(root,(ox,oy,w,h))
                GLib.idle_add(self.receive,token,pid,name,x,y,e.detail,(im,x-ox,y-oy),self.hover,prior)
        try:
            rec.record_enable_context(ctx,events)
        except Exception as ex:
            GLib.idle_add(self.failed,token,str(ex))
        finally:
            d.close()
            rec.close()

    def failed(self,token,msg):
        if self.session and self.session[0]==token:
            self.stop()
            self.error("Kayıt kesildi. "+msg)

    def receive(self,token,pid,name,x,y,button,im,hover,prior):
        if not self.session or token!=self.session[0]:
            return
        self.cancel_timer()
        obj=None
        if hover:
            hp,hx,hy,hobj,stamp=hover
            if hp==pid and abs(hx-x)<5 and abs(hy-y)<5 and time.monotonic()-stamp<0.45:
                obj=hobj
        try:
            app=find_app(pid)
            if not obj:
                obj=hit(app,x,y,name in NEMO)
        except GLib.Error:
            app=None
        data=[app,name,x,y,button,im,obj,pid,prior]
        self.pending.append(data)
        GLib.timeout_add(360,self.finish,data)

    def finish(self,data):
        if not any(row is data for row in self.pending):
            return
        self.pending=[row for row in self.pending if row is not data]
        app,name,x,y,button,im,obj,pid,prior=data
        result=opened(self.session[1],pid,prior) if self.session and not self.pending else None
        if not obj and name in NEMO and app:
            try:
                obj=selection(app,x,y)
            except GLib.Error:
                pass
        prefix="“{}” {}".format(*obj) if obj else "İşaretli noktaya"
        self.step(prefix+(" sağ tıklayın." if button==3 else " sol tıklayın."),
                  picture(*im,button,result))

    def stop(self):
        self.cancel_timer()
        if self.session:
            _,d,ctx=self.session
            self.session=None
            try:
                d.record_disable_context(ctx)
                d.sync()
            finally:
                d.close()
            for row in self.pending[:]:
                self.finish(row)
