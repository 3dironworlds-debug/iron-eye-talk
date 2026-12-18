import numpy as np

class PrecisionModel:
    """Small per-user ridge-regression gaze mapper with outlier rejection."""
    def __init__(self):
        self.wx=None; self.wy=None; self.mean=None; self.std=None

    def _expand(self,X):
        # nonlinear but tiny: raw + squared + selected binocular interactions
        X=np.asarray(X,dtype=float)
        return np.c_[X, X*X, X[:,0]*X[:,2], X[:,1]*X[:,3], np.ones(len(X))]

    def fit(self,features,targets):
        X=np.asarray(features,float); Y=np.asarray(targets,float)
        if X.ndim!=2 or X.shape[1]!=6 or Y.shape!=(len(X),2) or not np.isfinite(X).all() or not np.isfinite(Y).all() or len(X)<45: raise ValueError("not enough samples")
        # robust frame filtering using median absolute deviation
        med=np.median(X,axis=0); mad=np.median(np.abs(X-med),axis=0)+1e-5
        keep=np.all(np.abs(X-med)/(1.4826*mad)<5.0,axis=1)
        X=X[keep]; Y=Y[keep]
        if len(X)<45 or len(np.unique(Y,axis=0))<9: raise ValueError("insufficient calibration coverage")
        self.mean=X.mean(0); self.std=X.std(0)+1e-5
        Z=(X-self.mean)/self.std; P=self._expand(Z)
        lam=.025
        A=P.T@P+lam*np.eye(P.shape[1])
        self.wx=np.linalg.solve(A,P.T@Y[:,0]); self.wy=np.linalg.solve(A,P.T@Y[:,1])
        pred=np.c_[P@self.wx,P@self.wy]
        err=np.linalg.norm(pred-Y,axis=1)
        return float(np.median(err)),len(X)

    def predict(self,f):
        if self.wx is None:return None
        z=(np.asarray(f,float)-self.mean)/self.std
        P=self._expand(z[None,:])
        p=np.array([P@self.wx,P@self.wy],float).ravel()
        return np.clip(p,0,1)

    def dump(self):
        if self.wx is None:return None
        return {k:getattr(self,k).tolist() for k in ("wx","wy","mean","std")}
    def load(self,d):
        try:
            values={k:np.asarray(d[k],float) for k in ("wx","wy","mean","std")}
            if any(v.shape!=((15,) if k in ("wx","wy") else (6,)) or not np.isfinite(v).all() for k,v in values.items()) or np.any(values["std"]<=0):return False
            for k,v in values.items():setattr(self,k,v)
            return True
        except:return False
