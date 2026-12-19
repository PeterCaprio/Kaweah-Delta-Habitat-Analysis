#!/usr/bin/env python3
"""Prep data for the Tulare Lake / Kaweah delta map. Output: tulare/data/*"""
import numpy as np, geopandas as gpd, pyogrio, glob, json, os, zipfile, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import box
from pyproj import Transformer
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
R=os.environ.get('SRC','/home/user/sequoia_map/data/'); O=ROOT+'data/proc/'; os.makedirs(O,exist_ok=True)
CRS='EPSG:32611'
X0,X1,Y0,Y1=222000,342000,3966000,4036000
fr=dict(x0=X0,x1=X1,y0=Y0,y1=Y1); json.dump(fr,open(O+'frame.json','w'))
PAD=15000; bb=(X0-PAD,Y0-PAD,X1+PAD,Y1+PAD); B=box(*bb)
# DEM (SRTM 1") -> 30 m UTM grid
res=30.; W=int((X1-X0)/res); H=int((Y1-Y0)/res)
dem=np.full((H,W),np.nan,np.float32)
from rasterio.merge import merge
srcs=[rasterio.open(f) for f in glob.glob(R+'dem/N3[56]W1[12]?.hgt')]
mos,tf=merge(srcs,nodata=-32768); mos=mos[0].astype(np.float32); mos[mos<-1000]=np.nan
dst=np.full((H,W),np.nan,np.float32)
reproject(mos,dst,src_transform=tf,src_crs='EPSG:4326',dst_transform=from_origin(X0,Y1,res,res),dst_crs=CRS,resampling=Resampling.bilinear,src_nodata=np.nan,dst_nodata=np.nan)
np.save(O+'dem.npy',dst); print('dem',dst.shape,np.nanmin(dst),np.nanmax(dst))
# Kuchler + historic lakes (ESRP / Griggs et al. 1992)
E_=ROOT+'data/raw/esrp/'
k=gpd.read_file(E_+'kuchler_sjv.shp'); k=k.loc[:,~k.columns.duplicated()].to_crs(CRS); k=k[k.intersects(B)]; k.to_file(O+'kuchler.gpkg',driver='GPKG')
l=gpd.read_file(E_+'hist_lakes.shp'); l=l.loc[:,~l.columns.duplicated()].to_crs(CRS); l.to_file(O+'hist_lakes.gpkg',driver='GPKG'); print(l[['NAME','TYPE']])
# NHD
g=glob.glob(R+'nhd/x/*.gdb')[0]
fl=pyogrio.read_dataframe(g,layer='NHDFlowline',bbox=tuple(gpd.GeoSeries([B],crs=CRS).to_crs(4326).total_bounds)).to_crs(CRS)
fl=fl[['gnis_name','ftype','fcode','lengthkm','permanent_identifier','geometry']]; fl.to_file(O+'flow.gpkg',driver='GPKG')
wb=pyogrio.read_dataframe(g,layer='NHDWaterbody',bbox=tuple(gpd.GeoSeries([B],crs=CRS).to_crs(4326).total_bounds)).to_crs(CRS)
wb[['gnis_name','ftype','areasqkm','geometry']].to_file(O+'water.gpkg',driver='GPKG'); print('nhd',len(fl),len(wb))
# GNIS populated places
import pandas as pd
gn=gpd.read_file(R+'../../sequoia-grove-map/data/proc/gnis.gpkg'); print(gn.columns.tolist()[:12], gn.crs)
