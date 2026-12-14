"""Frozen direct readout, no model imports, no labels or training."""
import numpy as np

def need(ok,reason):
    if not ok: raise ValueError(reason)

def unpack_core(raw):
    need(type(raw) is bytes and len(raw)==2448,"B306 bytes")
    a=np.frombuffer(raw,dtype="<f8")
    need(np.isfinite(a).all(),"finite B306")
    return raw[128:] # R16 excluded; 290 readout parameters

def hybrid(native,typed,condition):
    need(native.shape==typed.shape and native.ndim==2 and native.shape[1]==6,"matched shape")
    need(native.dtype==typed.dtype==np.float64 and np.isfinite(native).all() and np.isfinite(typed).all(),"FP64")
    need(condition in ("C10","C01"),"only hybrid")
    f=np.concatenate((typed[:,:2],native[:,2:]),axis=1) if condition=="C10" else np.concatenate((native[:,:2],typed[:,2:]),axis=1)
    return f

def validate_hybrid(f,native,typed,condition):
    need(f.shape==native.shape==typed.shape and f.dtype==np.float64,"hybrid shape")
    # Independent column comparison, byte exact including signed zero.
    for col in range(6):
        expected=typed if (col<2)==(condition=="C10") else native
        need(condition in ("C10","C01") and f[:,col].tobytes()==expected[:,col].tobytes(),"substitution block")

def readout(raw,f):
    need(type(raw) is bytes and len(raw)==2320,"readout bytes")
    a=np.frombuffer(raw,dtype="<f8")
    need(f.ndim==2 and f.shape[1]==6 and len(f)>0 and f.dtype==np.float64 and np.isfinite(f).all() and np.isfinite(a).all(),"readout input")
    M=a[:192].reshape(32,6);b=a[192:224];V=a[224:288].reshape(2,32);d=a[288:290]
    z=np.maximum(f@M.T+b,0.)@V.T+d
    need(z.shape==(len(f),2) and np.isfinite(z).all(),"readout output")
    return z
