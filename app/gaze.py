import cv2, numpy as np
from collections import deque

# MediaPipe FaceMesh landmark indices: eye corners/lids + refined iris landmarks.
L_EYE=[33,133,159,145]; R_EYE=[362,263,386,374]
L_IRIS=[468,469,470,471,472]; R_IRIS=[473,474,475,476,477]

class GazeTracker:
    """CPU-friendly binocular gaze features using MediaPipe refined iris landmarks."""
    def __init__(self):
        self.last=None; self.quality=0.0
        self.mp=None; self.hist=deque(maxlen=5)
        try:
            import mediapipe as mp
            from mediapipe.python.solutions import face_mesh
            self.mp=mp
            self.mesh=face_mesh.FaceMesh(
                static_image_mode=False,max_num_faces=1,refine_landmarks=True,
                min_detection_confidence=.55,min_tracking_confidence=.55)
        except Exception:
            self.mesh=None

    def _pt(self,lm,i,w,h):
        p=lm[i]; return np.array([p.x*w,p.y*h],dtype=np.float32)

    def _eye_features(self,lm,c1,c2,iris_ids,w,h):
        a=self._pt(lm,c1,w,h); b=self._pt(lm,c2,w,h)
        ic=np.mean([self._pt(lm,i,w,h) for i in iris_ids],axis=0)
        vec=b-a; den=float(np.dot(vec,vec))
        if den<16:return None
        # horizontal position is invariant to scale and most translations
        u=float(np.dot(ic-a,vec)/den)
        eye_w=float(np.linalg.norm(vec))
        return u, ic, eye_w

    def process(self,frame):
        h,w=frame.shape[:2]
        preview=cv2.resize(frame,(320,240),interpolation=cv2.INTER_AREA)
        if self.mesh is None:
            return None,[],preview,0.0
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        res=self.mesh.process(rgb)
        if not res.multi_face_landmarks:
            self.hist.clear(); self.last=None; self.quality=0.0; return None,[],preview,0.0
        lm=res.multi_face_landmarks[0].landmark
        le=self._eye_features(lm,33,133,L_IRIS,w,h)
        re=self._eye_features(lm,362,263,R_IRIS,w,h)
        if not le or not re:
            self.hist.clear(); self.last=None; self.quality=0.0; return None,[],preview,0.0
        lu,lic,lw=le; ru,ric,rw=re
        # vertical iris position normalized between eyelids
        def vpos(ic,top,bottom):
            t=self._pt(lm,top,w,h); b=self._pt(lm,bottom,w,h)
            vec=b-t; den=max(9.0,float(np.dot(vec,vec)))
            return float(np.dot(ic-t,vec)/den)
        lv=vpos(lic,159,145); rv=vpos(ric,386,374)
        # Head-pose proxy from stable face geometry; calibration learns its influence.
        nose=self._pt(lm,1,w,h); lf=self._pt(lm,234,w,h); rf=self._pt(lm,454,w,h)
        facew=max(20.,float(np.linalg.norm(rf-lf)))
        headx=float((nose[0]-(lf[0]+rf[0])/2)/facew)
        forehead=self._pt(lm,10,w,h); chin=self._pt(lm,152,w,h)
        faceh=max(20.,float(np.linalg.norm(chin-forehead)))
        heady=float((nose[1]-(forehead[1]+chin[1])/2)/faceh)
        feat=np.array([lu,lv,ru,rv,headx,heady],dtype=np.float32)
        # reject implausible landmark frames
        good=(0.0<lu<1.0 and 0.0<ru<1.0 and .05<lv<2.0 and .05<rv<2.0 and lw>12 and rw>12)
        self.quality=.95 if good else .25
        if good:
            self.hist.append(feat)
            self.last=np.median(np.stack(tuple(self.hist)),axis=0).astype(np.float32)
        # rectangles only for visual feedback
        rects=[]
        for ids in ([33,133,159,145],[362,263,386,374]):
            pts=np.array([self._pt(lm,i,w,h) for i in ids])
            x1,y1=pts.min(0); x2,y2=pts.max(0)
            sx,sy=320/w,240/h
            rects.append((int(x1*sx),int(y1*sy),int((x2-x1)*sx),int((y2-y1)*sy)))
        return (self.last.copy() if good and self.last is not None else None),rects,preview,self.quality
