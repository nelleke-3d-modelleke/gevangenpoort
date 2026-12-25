"""lokale assen Gevangenpoort: x oost (stadszijde), y noord, 5 graden gedraaid; H(x,y) = laserhoogte in m NAP"""
import numpy as np, json, math, os
P=os.path.dirname(os.path.abspath(__file__)); O=(78256.25,390153.35); R=math.radians(-5); c,s=math.cos(R),math.sin(R)
a=np.load(P+'/dsm.npy'); a=np.where(np.isnan(a),0,a); bb=json.load(open(P+'/bbox.json'))
def lok(X,Y): X=np.asarray(X)-O[0]; Y=np.asarray(Y)-O[1]; return X*c+Y*s,-X*s+Y*c
def H(x,y):
    from scipy.ndimage import map_coordinates
    x,y=np.asarray(x,float),np.asarray(y,float); X=O[0]+x*c-y*s; Y=O[1]+x*s+y*c
    return map_coordinates(a,[(bb[3]-.25-Y)/.5,(X-bb[0]-.25)/.5],order=0)
