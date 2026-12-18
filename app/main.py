import os, sys, time, threading, tkinter as tk
from tkinter import messagebox
import cv2
import numpy as np
import pyperclip
from .gaze import GazeTracker
from .precision import PrecisionModel
from .predictor import Predictor
from .speech import speak_fa
from .settings import Settings

# translations for interface labels
TRANSLATIONS={'آیرون نگاه\u200cگو | Iron EyeTalk': 'Iron EyeTalk', 'آیرون نگاه\u200cگو': 'Iron EyeTalk', 'ارتباط و تایپ فارسی با نگاه': 'Gaze-based communication', 'تنظیمات': 'Settings', 'جمله\u200cهای سریع': 'Quick phrases', 'خواندن متن': 'Speak', 'ارسال به برنامه فعال': 'Copy text', 'کالیبراسیون': 'Calibration', 'دوربین': 'Camera', 'دوربین و وضعیت نگاه': 'Camera and gaze', 'دوربین خاموش است': 'Camera is off', 'متن شما': 'Your text', 'انتخاب با مکث نگاه • بدون نیاز به اینترنت': 'Dwell selection • Offline', '⌫ پاک': 'Backspace', 'فاصله': 'Space', 'پاک کردن متن': 'Clear', '🔊 بخوان': 'Speak', 'آماده — ابتدا دوربین را روشن و کالیبره کنید.': 'Ready — start camera and calibrate.', 'دوربین خاموش شد.': 'Camera stopped.', 'وب\u200cکم باز نشد.': 'Cannot open webcam.', 'دوربین روشن است. برای دقت بهتر کالیبراسیون را اجرا کنید.': 'Camera started. Run calibration.', 'ابتدا دوربین را روشن کنید.': 'Start the camera first.', 'ردیابی دقیق': 'Gaze tracking', 'MediaPipe در محیط نصب نشده است. INSTALL_AND_RUN.bat را دوباره اجرا کنید.': 'MediaPipe unavailable. Run INSTALL_AND_RUN.bat.', 'کالیبراسیون دقیق ۹ نقطه\u200cای شروع شد. فقط با چشم به نشانگر نگاه کنید.': 'Nine-point calibration started. Look at the target.', 'فقط با چشم به نقطه سبز نگاه کنید — سر را تا حد امکان ثابت نگه دارید': 'Look at the green target; keep your head still.', 'نمونه کافی نبود. نور صورت را بهتر کنید و دوباره کالیبره کنید.': 'Insufficient samples. Improve lighting and recalibrate.', 'کیفیت کالیبراسیون پایین بود؛ تایپ قفل است. دوباره کالیبره کنید.': 'Calibration quality too low. Gaze typing locked.', 'کالیبراسیون ثبت شد. اکنون آزمون اجباری حروف اجرا می\u200cشود.': 'Calibration saved. Required key validation follows.', 'کالیبراسیون {self.calib_i+1}/9 — فقط به نقطه سبز نگاه کنید.': 'Calibration {self.calib_i+1}/9 — look at green target.', 'چشم با کیفیت کافی دیده نشد؛ همین نقطه دوباره آزمایش می\u200cشود.': 'Insufficient tracking quality; retrying target.', 'آزمون نگاه با موفقیت تأیید شد ({self.val_hits}/{self.val_trials}). تایپ فعال است.': 'Gaze validation passed ({self.val_hits}/{self.val_trials}). Typing enabled.', 'آزمون نگاه تأیید نشد ({self.val_hits}/{self.val_trials}). تایپ قفل است؛ دوباره کالیبره کنید.': 'Validation failed ({self.val_hits}/{self.val_trials}). Recalibrate.', 'آزمون دقت': 'Accuracy test', 'دقت کافی نیست. برای جلوگیری از تایپ اشتباه، تایپ با نگاه فعال نشد.': 'Accuracy insufficient. Gaze typing remains disabled.', 'آزمون {self.val_i+1}/{len(self.val_chars)} — به حرف «{ch}» نگاه کنید و نگاه را ثابت نگه دارید.': 'Test {self.val_i+1}/{len(self.val_chars)} — look steadily at {ch}.', 'حرف «{ch}» درست تشخیص داده شد ✓': 'Key {ch} detected correctly ✓', 'حرف «{ch}» درست تشخیص داده نشد ✗': 'Key {ch} not detected correctly ✗', 'متن در کلیپ\u200cبورد قرار گرفت؛ در برنامه مقصد Ctrl+V بزنید.': 'Copied. Press Ctrl+V in destination app.', 'تنظیمات دسترس\u200cپذیری': 'Accessibility settings', 'زمان مکث برای انتخاب (میلی\u200cثانیه)': 'Dwell time (milliseconds)', 'عدد کمتر = تایپ سریع\u200cتر • عدد بیشتر = انتخاب مطمئن\u200cتر': 'Shorter = faster • Longer = more deliberate', 'تنظیمات ذخیره شد.': 'Settings saved.', 'ذخیره تنظیمات': 'Save settings', 'کالیبراسیون دقیق قبلی بارگذاری شد؛ برای ایمنی تایپ، آزمون حروف را با «کالیبراسیون» اجرا کنید.': 'Previous calibration loaded; run calibration before gaze typing.'}
BG='#0b1018'; PANEL='#111927'; PANEL2='#172235'; TEXT='#eef4ff'; MUTED='#91a1b8'; ACCENT='#36d1b4'; ACTIVE='#244f49'; DANGER='#e06464'
FA_KEYS=[
 ['ض','ص','ث','ق','ف','غ','ع','ه','خ','ح','ج','چ'],
 ['ش','س','ی','ب','ل','ا','ت','ن','م','ک','گ'],
 ['ظ','ط','ز','ر','ذ','د','پ','و','ژ','ی'],
]

class App:
    def __init__(self, root):
        self.root=root; self.settings=Settings(os.path.dirname(os.path.dirname(__file__))); self.en=self.settings.data.get('language')=='en'; root.title(self.tr('آیرون نگاه‌گو | Iron EyeTalk'))
        root.configure(bg=BG); root.geometry('1280x760'); root.minsize(980,650)
        self.jobs=set(); self.cap=None; self.running=False; self.tracker=GazeTracker(); self.raw=None
        self.precision=PrecisionModel(); self.gaze_enabled=False; self.validation_active=False
        self.calibration_active=False; self.calib_features=[]; self.calib_xy=[]; self.calib_target=None; self.calib_overlay=None; self.calib_canvas=None
        self.calib_points=[(.12,.16),(.50,.16),(.88,.16),(.12,.50),(.50,.50),(.88,.50),(.12,.84),(.50,.84),(.88,.84)]
        self.val_chars=list('ABCDE') if self.en else ['م','ر','ک','ا','ن']; self.val_i=0; self.val_hits=0; self.val_trials=0; self.validation_collect=False; self.validation_samples=[]
        base=os.path.dirname(os.path.dirname(__file__)); self.settings=Settings(base)
        self.calib={}; self.calib_targets=[]; self.calib_i=0; self.samples=[]; self.M=None
        self.dwell_target=None; self.dwell_start=0; self.dwell_ms=int(self.settings.data.get('dwell_ms',800))
        self.pred=Predictor(os.path.join(base,'data','words_en.txt' if self.en else 'words_fa.txt'),os.path.join(base,'data','learned_en.tsv' if self.en else 'learned_words.tsv'))
        self.buttons=[]; self.suggest_buttons=[]; self.status=tk.StringVar(value=self.tr('آماده — ابتدا دوربین را روشن و کالیبره کنید.'))
        self.text=tk.StringVar(value=''); self._build(); self._refresh_suggestions()
        root.protocol('WM_DELETE_WINDOW',self.close)

    def _after(self,ms,fn):
        def call():
            self.jobs.discard(job)
            fn()
        job=self.root.after(ms,call); self.jobs.add(job)

    def _cancel_jobs(self):
        for job in self.jobs:self.root.after_cancel(job)
        self.jobs.clear()

    def tr(self,text):
        return TRANSLATIONS.get(text,text) if self.en else text

    def switch_language(self):
        self.settings.data['language']='fa' if self.en else 'en'
        self.settings.save()
        self.close()
        os.execl(sys.executable,sys.executable,os.path.join(os.path.dirname(os.path.dirname(__file__)),'run.py'))

    def _build(self):
        top=tk.Frame(self.root,bg=BG); top.pack(fill='x',padx=22,pady=(18,8))
        tk.Label(top,text=self.tr('آیرون نگاه‌گو'),font=('Segoe UI',24,'bold'),fg=TEXT,bg=BG).pack(side='left' if self.en else 'right')
        tk.Label(top,text=self.tr('ارتباط و تایپ فارسی با نگاه'),font=('Segoe UI',11),fg=MUTED,bg=BG).pack(side='left' if self.en else 'right',padx=14,pady=(9,0))
        for txt,cmd in [('FA / EN',self.switch_language),(self.tr('تنظیمات'),self.open_settings),(self.tr('جمله‌های سریع'),self.quick_phrases),(self.tr('خواندن متن'),self.speak),(self.tr('ارسال به برنامه فعال'),self.send_text),(self.tr('کالیبراسیون'),self.start_calibration),(self.tr('دوربین'),self.toggle_camera)]:
            tk.Button(top,text=txt,command=cmd,font=('Segoe UI',10,'bold'),bg=PANEL2,fg=TEXT,activebackground=ACTIVE,activeforeground=TEXT,bd=0,padx=7,pady=9,cursor='hand2').pack(side='left',padx=4)

        body=tk.Frame(self.root,bg=BG); body.pack(fill='both',expand=True,padx=22,pady=8)
        left=tk.Frame(body,bg=PANEL,width=300); left.pack(side='left',fill='y',padx=(0,12)); left.pack_propagate(False)
        tk.Label(left,text=self.tr('دوربین و وضعیت نگاه'),font=('Segoe UI',13,'bold'),fg=TEXT,bg=PANEL).pack(anchor='e',padx=16,pady=(15,8))
        self.video=tk.Label(left,bg='#05080d',fg=MUTED,text=self.tr('دوربین خاموش است'),font=('Segoe UI',11)); self.video.pack(fill='x',padx=14,pady=8,ipady=70)
        self.dot=tk.Canvas(left,width=250,height=150,bg='#0a111b',highlightthickness=0); self.dot.pack(padx=14,pady=10)
        self.dot.create_rectangle(5,5,245,145,outline='#26364e'); self.dot_id=self.dot.create_oval(119,69,131,81,fill=ACCENT,outline='')
        tk.Label(left,textvariable=self.status,wraplength=260,justify='right',font=('Segoe UI',10),fg=MUTED,bg=PANEL).pack(fill='x',padx=16,pady=10)
        tk.Label(left,text=self.tr('انتخاب با مکث نگاه • بدون نیاز به اینترنت'),font=('Segoe UI',9),fg=ACCENT,bg=PANEL).pack(side='bottom',pady=16)

        main=tk.Frame(body,bg=BG); main.pack(side='left' if self.en else 'right',fill='both',expand=True)
        out=tk.Frame(main,bg=PANEL); out.pack(fill='x')
        tk.Label(out,text=self.tr('متن شما'),font=('Segoe UI',11,'bold'),fg=MUTED,bg=PANEL).pack(anchor='e',padx=16,pady=(10,0))
        self.entry=tk.Entry(out,textvariable=self.text,justify='left' if self.en else 'right',font=('Segoe UI',22),bg=PANEL,fg=TEXT,insertbackground=TEXT,relief='flat')
        self.entry.pack(fill='x',padx=16,pady=(4,12),ipady=8); self.entry.bind('<KeyRelease>',lambda e:self._refresh_suggestions())
        sug=tk.Frame(main,bg=BG); sug.pack(fill='x',pady=10)
        for i in range(5):
            b=self._gaze_button(sug,'—',lambda i=i:self.choose_suggestion(i),height=1); b.pack(side='left' if self.en else 'right',fill='x',expand=True,padx=3); self.suggest_buttons.append(b)
        kb=tk.Frame(main,bg=BG); kb.pack(fill='both',expand=True)
        for row in (['QWERTYUIOP','ASDFGHJKL','ZXCVBNM'] if self.en else FA_KEYS):
            r=tk.Frame(kb,bg=BG); r.pack(fill='both',expand=True,pady=3)
            for ch in row:
                b=self._gaze_button(r,ch,lambda c=ch:self.add_char(c)); b.pack(side='left' if self.en else 'right',fill='both',expand=True,padx=3)
        r=tk.Frame(kb,bg=BG); r.pack(fill='both',expand=True,pady=3)
        for txt,cmd,w in [(self.tr('⌫ پاک'),self.backspace,1),(self.tr('فاصله'),lambda:self.add_char(' '),3),(self.tr('پاک کردن متن'),self.clear,1),(self.tr('🔊 بخوان'),self.speak,1)]:
            b=self._gaze_button(r,txt,cmd); b.pack(side='left' if self.en else 'right',fill='both',expand=True,padx=3)

    def _gaze_button(self,parent,text,cmd,height=2):
        b=tk.Button(parent,text=text,command=cmd,font=('Segoe UI',12,'bold'),height=height,bg=PANEL2,fg=TEXT,activebackground=ACTIVE,activeforeground=TEXT,bd=0,cursor='hand2')
        b._cmd=cmd; self.buttons.append(b); return b

    def toggle_camera(self):
        if self.running:
            self._cancel_jobs(); self.running=False; self.gaze_enabled=False; self.validation_active=False; self.validation_collect=False; self.calibration_active=False; self._close_calibration_overlay(); self._reset_dwell()
            if self.cap: self.cap.release(); self.cap=None
            self.video.config(image='',text=self.tr('دوربین خاموش است')); self.status.set(self.tr('دوربین خاموش شد.'))
        else:
            self.cap=cv2.VideoCapture(int(self.settings.data.get('camera',0)),cv2.CAP_DSHOW if os.name=='nt' else cv2.CAP_ANY)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,640); self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480); self.cap.set(cv2.CAP_PROP_FPS,20)
            if not self.cap.isOpened(): self.cap.release(); self.cap=None; messagebox.showerror(self.tr('دوربین'),self.tr('وب‌کم باز نشد.')); return
            self.running=True; self.status.set(self.tr('دوربین روشن است. برای دقت بهتر کالیبراسیون را اجرا کنید.')); self._camera_loop()

    def _camera_loop(self):
        if not self.running: return
        ok,frame=self.cap.read()
        if ok:
            self.raw,eyes,small,q=self.tracker.process(frame)
            for x,y,w,h in eyes: cv2.rectangle(small,(x,y),(x+w,y+h),(54,209,180),1)
            rgb=cv2.cvtColor(cv2.resize(small,(270,180)),cv2.COLOR_BGR2RGB)
            from PIL import Image, ImageTk
            im=ImageTk.PhotoImage(Image.fromarray(rgb)); self.video.configure(image=im,text=''); self.video.image=im
            if self.calibration_active and self.raw is not None and q>.7 and self.calib_target is not None:
                self.calib_features.append(self.raw.copy()); self.calib_xy.append(self.calib_target)
            mapped=self.precision.predict(self.raw) if self.raw is not None else None
            if mapped is not None:
                gx,gy=map(float,mapped); self.dot.coords(self.dot_id,5+gx*234-6,5+gy*134-6,5+gx*234+6,5+gy*134+6)
                if self.validation_collect and q>.7:
                    self.validation_samples.append(np.asarray(mapped,dtype=float))
                if self.gaze_enabled and not self.validation_active and q>.7:self._dwell(gx,gy)
                else:self._reset_dwell()
            else:self._reset_dwell()
        else:self._reset_dwell()
        self._after(55,self._camera_loop)

    def start_calibration(self):
        if self.calib_overlay is not None or self.validation_active:return
        if not self.running:
            messagebox.showinfo(self.tr('کالیبراسیون'),self.tr('ابتدا دوربین را روشن کنید.')); return
        if getattr(self.tracker,'mesh',None) is None:
            messagebox.showerror(self.tr('ردیابی دقیق'),self.tr('MediaPipe در محیط نصب نشده است. INSTALL_AND_RUN.bat را دوباره اجرا کنید.')); return
        self.gaze_enabled=False; self.validation_active=False; self.calibration_active=True
        self.calib_features=[]; self.calib_xy=[]; self.calib_i=0
        self.status.set(self.tr('کالیبراسیون دقیق ۹ نقطه‌ای شروع شد. فقط با چشم به نشانگر نگاه کنید.'))
        self._precision_calib_step()

    def _close_calibration_overlay(self):
        if self.calib_overlay is not None:
            try: self.calib_overlay.destroy()
            except Exception: pass
        self.calib_overlay=None; self.calib_canvas=None

    def _draw_calibration_target(self,tx,ty):
        self.root.update_idletasks()
        if self.calib_overlay is None or not self.calib_overlay.winfo_exists():
            w=max(900,self.root.winfo_width()); h=max(600,self.root.winfo_height())
            x=self.root.winfo_rootx(); y=self.root.winfo_rooty()
            self.calib_overlay=tk.Toplevel(self.root)
            self.calib_overlay.overrideredirect(True)
            self.calib_overlay.geometry(f'{w}x{h}+{x}+{y}')
            self.calib_overlay.configure(bg=BG)
            self.calib_overlay.attributes('-topmost',True)
            self.calib_overlay.bind('<Escape>',lambda e:self.toggle_camera())
            self.calib_overlay.focus_force()
            self.calib_canvas=tk.Canvas(self.calib_overlay,bg=BG,highlightthickness=0)
            self.calib_canvas.pack(fill='both',expand=True)
        c=self.calib_canvas; c.delete('all')
        w=max(1,c.winfo_width()); h=max(1,c.winfo_height())
        if w<=1 or h<=1:
            self.calib_overlay.update_idletasks(); w=self.calib_overlay.winfo_width(); h=self.calib_overlay.winfo_height()
        x=float(tx)*w; y=float(ty)*h
        c.create_text(w/2,42,text=self.tr('فقط با چشم به نقطه سبز نگاه کنید — سر را تا حد امکان ثابت نگه دارید'),
                      fill=TEXT,font=('Segoe UI',15,'bold'))
        c.create_oval(x-19,y-19,x+19,y+19,outline=ACCENT,width=3)
        c.create_oval(x-7,y-7,x+7,y+7,fill=ACCENT,outline='')

    def _precision_calib_step(self):
        if self.calib_i>=len(self.calib_points):
            self.calibration_active=False; self.calib_target=None; self._close_calibration_overlay()
            try:
                err,n=self.precision.fit(self.calib_features,self.calib_xy)
            except Exception:
                self.status.set(self.tr('نمونه کافی نبود. نور صورت را بهتر کنید و دوباره کالیبره کنید.')); return
            if err>.16:
                self.status.set(self.tr('کیفیت کالیبراسیون پایین بود؛ تایپ قفل است. دوباره کالیبره کنید.')); return
            self.settings.data['precision_calibration']=self.precision.dump(); self.settings.save()
            self.status.set(self.tr('کالیبراسیون ثبت شد. اکنون آزمون اجباری حروف اجرا می‌شود.'))
            self._after(500,self._start_validation); return
        self.calib_target=self.calib_points[self.calib_i]
        tx,ty=self.calib_target
        self._draw_calibration_target(tx,ty)
        self.status.set((f'Calibration {self.calib_i+1}/9 — look at green target.' if self.en else f'کالیبراسیون {self.calib_i+1}/9 — فقط به نقطه سبز نگاه کنید.'))
        # discard settling frames, then collect ~1.4 sec of high-quality samples
        self.calibration_active=False
        self._after(500,self._begin_point_samples)

    def _begin_point_samples(self):
        self.calibration_active=True
        before=len(self.calib_features)
        self._after(1400,lambda:self._finish_point_samples(before))

    def _finish_point_samples(self,before):
        self.calibration_active=False
        got=len(self.calib_features)-before
        if got<8:
            self.status.set(self.tr('چشم با کیفیت کافی دیده نشد؛ همین نقطه دوباره آزمایش می‌شود.'))
            self._after(500,self._precision_calib_step); return
        self.calib_i+=1; self._after(250,self._precision_calib_step)

    def _start_validation(self):
        self.validation_active=True; self.gaze_enabled=False; self.val_i=0; self.val_hits=0; self.val_trials=0
        self._validation_step()

    def _find_char_center(self,ch):
        for b in self.buttons:
            if b.cget('text')==ch:
                self.root.update_idletasks()
                x=(b.winfo_rootx()-self.root.winfo_rootx()+b.winfo_width()/2)/max(1,self.root.winfo_width())
                y=(b.winfo_rooty()-self.root.winfo_rooty()+b.winfo_height()/2)/max(1,self.root.winfo_height())
                return np.array([x,y])
        return None

    def _validation_step(self):
        if self.val_i>=len(self.val_chars):
            self.validation_active=False
            score=self.val_hits/max(1,self.val_trials)
            if score>=.8:
                self.gaze_enabled=True
                self.status.set((f'Gaze validation passed ({self.val_hits}/{self.val_trials}). Typing enabled.' if self.en else f'آزمون نگاه با موفقیت تأیید شد ({self.val_hits}/{self.val_trials}). تایپ فعال است.'))
                self.settings.data['precision_calibration']=self.precision.dump(); self.settings.save()
            else:
                self.gaze_enabled=False
                self.status.set((f'Validation failed ({self.val_hits}/{self.val_trials}). Recalibrate.' if self.en else f'آزمون نگاه تأیید نشد ({self.val_hits}/{self.val_trials}). تایپ قفل است؛ دوباره کالیبره کنید.'))
                messagebox.showwarning(self.tr('آزمون دقت'),self.tr('دقت کافی نیست. برای جلوگیری از تایپ اشتباه، تایپ با نگاه فعال نشد.'))
            return
        ch=self.val_chars[self.val_i]
        self.status.set((f'Test {self.val_i+1}/{len(self.val_chars)} — look steadily at {ch}.' if self.en else f'آزمون {self.val_i+1}/{len(self.val_chars)} — به حرف «{ch}» نگاه کنید و نگاه را ثابت نگه دارید.'))
        self._after(650,lambda:self._begin_validation_capture(ch))

    def _begin_validation_capture(self,ch):
        self.validation_samples=[]; self.validation_collect=True
        self._after(850,lambda:self._capture_validation(ch))

    def _capture_validation(self,ch):
        self.validation_collect=False
        target=self._find_char_center(ch); self.val_trials+=1
        pred=np.median(np.stack(self.validation_samples),axis=0) if len(self.validation_samples)>=5 else None
        ok=False
        if target is not None and pred is not None and self.tracker.quality>.7:
            # validation radius intentionally stricter than a typical key footprint
            dist=float(np.linalg.norm(np.asarray(pred)-target))
            ok=dist<.105 and self.root.winfo_containing(self.root.winfo_rootx()+int(pred[0]*self.root.winfo_width()),self.root.winfo_rooty()+int(pred[1]*self.root.winfo_height())) in [b for b in self.buttons if b.cget("text")==ch]
        if ok:
            self.val_hits+=1; self.status.set((f'Key {ch} detected correctly ✓' if self.en else f'حرف «{ch}» درست تشخیص داده شد ✓'))
        else:
            self.status.set((f'Key {ch} not detected correctly ✗' if self.en else f'حرف «{ch}» درست تشخیص داده نشد ✗'))
        self.val_i+=1; self._after(650,self._validation_step)

    def _mapped(self,raw):
        p=self.precision.predict(raw) if raw is not None else None
        return (.5,.5) if p is None else (float(p[0]),float(p[1]))

    def _reset_dwell(self):
        if self.dwell_target:self.dwell_target.config(bg=PANEL2)
        self.dwell_target=None
        self.dwell_start=0

    def _dwell(self,gx,gy):
        if not self.gaze_enabled:return
        x=self.root.winfo_rootx()+int(gx*self.root.winfo_width()); y=self.root.winfo_rooty()+int(gy*self.root.winfo_height())
        try:w=self.root.winfo_containing(x,y)
        except:return
        target=w if w in self.buttons else None
        now=time.monotonic()
        if target is not self.dwell_target:
            if self.dwell_target:
                try:self.dwell_target.config(bg=PANEL2)
                except:pass
            self.dwell_target=target; self.dwell_start=now
            if target:target.config(bg=ACTIVE)
        elif target and (now-self.dwell_start)*1000>=self.dwell_ms:
            self.dwell_start=float("inf"); target.invoke()

    def current_prefix(self):
        t=self.text.get(); return t.split()[-1] if t and not t.endswith(' ') else ''
    def _refresh_suggestions(self):
        vals=self.pred.suggest(self.current_prefix(),5)
        for i,b in enumerate(self.suggest_buttons): b.config(text=vals[i] if i<len(vals) else '—')
    def choose_suggestion(self,i):
        b=self.suggest_buttons[i]; word=b.cget('text')
        if word=='—':return
        t=self.text.get(); parts=t.split(' '); parts[-1]=word; self.text.set(' '.join(parts)+' '); self._refresh_suggestions()
    def add_char(self,c): self.text.set(self.text.get()+c); self._refresh_suggestions()
    def backspace(self): self.text.set(self.text.get()[:-1]); self._refresh_suggestions()
    def clear(self): self.text.set(''); self._refresh_suggestions()
    def speak(self):
        ok,msg=speak_fa(self.text.get(), "en" if self.en else "fa"); self.status.set(msg)
    def send_text(self):
        t=self.text.get().strip()
        if not t:return
        self.root.clipboard_clear(); self.root.clipboard_append(t); self.status.set(self.tr('متن در کلیپ‌بورد قرار گرفت؛ در برنامه مقصد Ctrl+V بزنید.'))

    def open_settings(self):
        w=tk.Toplevel(self.root); w.title(self.tr('تنظیمات دسترس‌پذیری')); w.configure(bg=PANEL); w.geometry('430x260'); w.transient(self.root)
        tk.Label(w,text=self.tr('زمان مکث برای انتخاب (میلی‌ثانیه)'),bg=PANEL,fg=TEXT,font=('Segoe UI',11,'bold')).pack(anchor='e',padx=20,pady=(22,6))
        v=tk.IntVar(value=self.dwell_ms); sc=tk.Scale(w,from_=400,to=1800,resolution=50,orient='horizontal',variable=v,bg=PANEL,fg=TEXT,highlightthickness=0,length=360); sc.pack()
        tk.Label(w,text=self.tr('عدد کمتر = تایپ سریع‌تر • عدد بیشتر = انتخاب مطمئن‌تر'),bg=PANEL,fg=MUTED,font=('Segoe UI',9)).pack(pady=8)
        def save(): self.dwell_ms=v.get(); self.settings.data['dwell_ms']=self.dwell_ms; self.settings.save(); self.status.set(self.tr('تنظیمات ذخیره شد.')); w.destroy()
        tk.Button(w,text=self.tr('ذخیره تنظیمات'),command=save,bg=ACTIVE,fg=TEXT,bd=0,padx=20,pady=10,font=('Segoe UI',10,'bold')).pack(pady=12)

    def quick_phrases(self):
        base=os.path.dirname(os.path.dirname(__file__)); path=os.path.join(base,'data','quick_phrases_en.txt' if self.en else 'quick_phrases_fa.txt')
        try: phrases=[x.strip() for x in open(path,encoding='utf8') if x.strip()]
        except: phrases=[]
        w=tk.Toplevel(self.root); w.title(self.tr('جمله‌های سریع')); w.configure(bg=PANEL); w.geometry('560x420')
        for p in phrases:
            tk.Button(w,text=p,anchor='e',command=lambda x=p:(self.text.set(x),self._refresh_suggestions(),w.destroy()),bg=PANEL2,fg=TEXT,bd=0,pady=10,font=('Segoe UI',11)).pack(fill='x',padx=16,pady=3)

    def close(self):
        self._cancel_jobs(); self.running=False
        if self.cap:self.cap.release()
        if self.tracker.mesh is not None:self.tracker.mesh.close()
        self.root.destroy()

def main():
    root=tk.Tk()
    try:
        root.tk.call('tk','scaling',1.15)
    except: pass
    app=App(root)
    cal=app.settings.data.get('precision_calibration')
    if cal and app.precision.load(cal):
        app.status.set(app.tr('کالیبراسیون دقیق قبلی بارگذاری شد؛ برای ایمنی تایپ، آزمون حروف را با «کالیبراسیون» اجرا کنید.'))
    root.mainloop()
