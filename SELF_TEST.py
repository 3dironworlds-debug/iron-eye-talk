import os,sys,struct,traceback

root=os.path.dirname(os.path.abspath(__file__))
logdir=os.path.join(root,"BuildLogs")
os.makedirs(logdir,exist_ok=True)
logpath=os.path.join(logdir,"self-test.log")

class Tee:
    def __init__(self,*streams):
        self.streams=list(streams)
    def write(self,s):
        for x in tuple(self.streams):
            try:
                x.write(s)
                x.flush()
            except Exception:
                pass
        return len(s)
    def flush(self):
        for x in tuple(self.streams):
            try:
                x.flush()
            except Exception:
                pass

def main():
    original_stdout=sys.stdout
    original_stderr=sys.stderr
    lf=open(logpath,"w",encoding="utf-8",errors="replace")
    tee_out=Tee(original_stdout,lf)
    tee_err=Tee(original_stderr,lf)
    sys.stdout=tee_out
    sys.stderr=tee_err
    rc=0

    def step(name,fn,code):
        print("[TEST] "+name,flush=True)
        try:
            v=fn()
            print("[PASS] "+name,flush=True)
            return v
        except Exception:
            print("[FAIL] "+name,flush=True)
            traceback.print_exc()
            raise RuntimeError(code)

    try:
        print("Iron EyeTalk 3.2.4 - Runtime self-test")
        print("Python:",sys.version)
        print("Executable:",sys.executable)

        if sys.version_info[:2] != (3,11):
            print("[FAIL] Python 3.11 required")
            return 2
        if struct.calcsize("P")*8 != 64:
            print("[FAIL] 64-bit Python required")
            return 3

        def test_tk():
            import tkinter as tk
            r=tk.Tk()
            r.withdraw()
            r.update_idletasks()
            patch=r.tk.call("info","patchlevel")
            r.destroy()
            print("Tk:",patch)
            return patch
        step("Tkinter/Tcl-Tk GUI runtime",test_tk,4)

        def test_core():
            import numpy as np
            import cv2
            from PIL import Image,ImageTk
            import pyperclip
            print("NumPy:",np.__version__)
            print("OpenCV:",cv2.__version__)
            print("Pillow:",Image.__version__)
            print("pyperclip:",getattr(pyperclip,"__version__","unknown"))
            return np,cv2
        step("Core imports",test_core,5)

        def test_mp_import():
            import mediapipe as mp
            from mediapipe.python.solutions import face_mesh
            print("MediaPipe:",mp.__version__)
            return mp,face_mesh
        mp,face_mesh=step("MediaPipe classic FaceMesh import",test_mp_import,6)

        def test_mesh():
            mesh=face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=.5,
                min_tracking_confidence=.5,
            )
            try:
                pass
            finally:
                mesh.close()
        step("FaceMesh native graph initialization",test_mesh,7)

        print("\nSELF TEST PASS",flush=True)
        rc=0

    except RuntimeError as e:
        try:
            rc=int(str(e))
        except Exception:
            rc=99
    except Exception:
        print("[FAIL] Unexpected self-test error",flush=True)
        traceback.print_exc()
        rc=98
    finally:
        # Critical fix: never leave stdout/stderr pointing at a log file that is
        # about to be closed. Native MediaPipe/ABSL cleanup can emit messages
        # during interpreter shutdown.
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        except Exception:
            pass
        sys.stdout=original_stdout
        sys.stderr=original_stderr
        try:
            lf.flush()
            lf.close()
        except Exception:
            pass

    return rc

if __name__=="__main__":
    raise SystemExit(main())
