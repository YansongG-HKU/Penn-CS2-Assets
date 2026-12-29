"""Preserve exact window UV corners and track room visibility by LOD.
Only the _Win files undergo editing. Body, _Gls, settings and texture references are locked.
"""
from geo import *
from panel_see import rays
from window_delta import diffidx,rows,delta,domains
from edge_class import classify
from surface import Asset,flat
from window_match import support
from precision import overlap
from visibility import Wgrid
from rays import Mesh
import shapely as sh
from scipy.spatial import cKDTree
def native(d,k,l):
    return Asset(d/'staged',d/'cache',k,j(d/'index.json')[k]['base'],l,'_Win')
def soup(t,q):
    m=Mesh(t.reshape(-1,3),np.arange(t.size//3).reshape(-1,3))
    m.uv=q
    return m
def visibility(b,w,ix,n=18,az=48):
    angles=(-87,-60,-40,-22,-10,-5,-1,-.1,.1,1,5,10,22,40,65,85,89)
    face=rays(b,w,ix,n,az,False,angles)
    return dict(grid=n,az=az,el=len(angles),indices=list(map(int,ix)),exposures=face.tolist())
