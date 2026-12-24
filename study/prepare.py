"""Public archive to row features. Keep the two source archives outside the result folder."""
from pathlib import Path
import numpy as np
import sys, hashlib, urllib.request, zipfile, io
from sklearn.datasets import load_svmlight_file

BASE='https://archive.ics.uci.edu/static/public/'
FILES={
 'hyd':('447/condition+monitoring+of+hydraulic+systems.zip','24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2'),
 'gas':('224/gas+sensor+array+drift+dataset.zip','91e8f466f202e7a093d657673ce47311c3e90416f7df3057966058961c351fe4')}
def archive(tag,root):
    root.mkdir(exist_ok=True,parents=True)
    file=root/(tag+'.zip')
    url,sha=FILES[tag]
    if not file.exists():
        with urllib.request.urlopen(BASE+url,timeout=240) as r:
            raw=r.read()
        if hashlib.sha256(raw).hexdigest()!=sha: raise ValueError('Check UCI release or download again')
        file.write_bytes(raw)
    if hashlib.sha256(file.read_bytes()).hexdigest()!=sha: raise ValueError('Bad checksum: '+str(file))
    return zipfile.ZipFile(file)

def summary(x):
    return np.column_stack([x.mean(1),x.std(1),x.min(1),x.max(1),x[:,-1]-x[:,0],
                   np.abs(np.diff(x,axis=1)).mean(1),x.reshape(len(x),12,-1).mean(2)])
def hyd(root):
    panels=[['TS1','TS2','TS3','TS4','VS1'],['FS1','FS2'],['EPS1'],['PS1','PS2','PS3'],['PS4','PS5','PS6']]
    costs=[]; features=[]; groups=[]
    with archive('hyd',root) as z:
        profile=np.loadtxt(z.open('profile.txt'),dtype=int)
        for j,panel in enumerate(panels):
            nval=0
            for name in panel:
                d=np.loadtxt(z.open(name+'.txt'))
                assert len(d)==2205 and np.isfinite(d).all()
                nval+=d.shape[1]; s=summary(d)
                features.append(s); groups.extend([j]*s.shape[1])
            costs.append(nval)
    assert costs==[300,1200,6000,18000,18000]
    np.savez_compressed(root/'hyd.npz',x=np.column_stack(features),y=profile[:,2],block=profile[:,0],
               profile=profile,group=groups,cost=costs)

def gas(root):
    features=[]; batch=[]; labels=[]
    with archive('gas',root) as z:
        for i in range(1,11):
            a,y=load_svmlight_file(io.BytesIO(z.read('Dataset/batch%d.dat'%i)),zero_based=False,n_features=128)
            features.append(a.toarray()); labels.extend(y.astype(int)-1); batch.extend([i]*len(y))
    X=np.vstack(features)
    assert X.shape==(13910,128) and np.isfinite(X).all()
    np.savez_compressed(root/'gas.npz',x=X,y=labels,block=batch,group=np.repeat(np.arange(16)%4,8),cost=[32]*4)

if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'input')
    for tag,fn in [('hyd',hyd),('gas',gas)]:
        fn(root)
        data=np.load(root/(tag+'.npz'))
        print(tag,data['x'].shape,np.unique(data['block'],return_counts=True),flush=True)
