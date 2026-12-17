# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 15:34:44 2026

@author: Lucas.Beem

make site figure for olsky
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'../../lookup'))

import paths
import numpy as np
from osgeo import gdal, osr
import pyproj
import pylab as pl
import pandas as pd
import geopandas as gpd
import shapely 
import shapely.plotting as spl
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


def load_basemap(filename):
    
    
    dataset = gdal.Open(filename)
    rgb_array = dataset.ReadAsArray()
    red_band = rgb_array[0, :, :]
    green_band = rgb_array[1, :, :]
    blue_band = rgb_array[2, :, :]
    base_map = np.dstack((red_band, green_band, blue_band))
    
    geotransform = dataset.GetGeoTransform()
    x_origin, pixel_width, _, y_origin, _, pixel_height = geotransform
    cols = dataset.RasterXSize
    rows = dataset.RasterYSize
    
    ulx = x_origin 
    uly = y_origin
    lrx = x_origin + (cols * pixel_width)
    lry = y_origin + (rows * pixel_height)
    
    

    projection = osr.SpatialReference(wkt=dataset.GetProjection()).GetAttrValue('AUTHORITY',1)
    P = pyproj.Transformer.from_crs("EPSG:{}".format(projection), "EPSG:32619", always_xy=True)
    ulx,uly = P.transform(ulx,uly)
    lrx,lry = P.transform(lrx,lry)
    
    ll = np.array([ulx,lrx,lry,uly])/1000
    
    
    return base_map,ll,projection

#%%
# load vexcel tiles 
basepath = paths.aerial_images +'/olsky'

basemaps = []

for i in range(1,13):
   basemaps.append(load_basemap(basepath+'/olsky_{}.tif'.format(i)))


#%%
fig = pl.figure(1,figsize=[8.5,11])
fig.clf()
ax = fig.add_subplot(111)

ll1 = []
ll2 = []
ll3 = []
ll4 = []
for bmap in basemaps:
    ax.imshow(bmap[0],extent=bmap[1])
    ll1.append(bmap[1][0])
    ll2.append(bmap[1][1])
    ll3.append(bmap[1][2])
    ll4.append(bmap[1][3])


ax.set_xlim(min(ll1),max(ll2))
ax.set_ylim(min(ll3),max(ll4))

ax.arrow(381, 4933.6, -.1,0 ,head_width=.02,head_length=.03, fc='w',ec='w')
ax.text(381, 4933.6,'Farrington Mountain\nLandfill',va='center',color='w')

ax.arrow(379.9,4933.72,.1,0,head_width=.02,head_length=.03, fc='w',ec='w')
ax.text(379.9,4933.72,'Olsky Landfill',ha='right',color='w',va='center')
ax.text(379.4,4932.69, 'Androscoggin River',color='w',rotation=-36,va='top')
ax.text(380.174,4932.474, 'Route 2',color='w',rotation=-36,va='top')
ax.text(379.307,4933.629, 'Highland Terrace',color='w',rotation=-75,va='top')

wells = [[379.8, 4933.22,'Oakdale Country Club'],
         [379.30,4933.90,'Well1']
         ]

for well in wells:
    ax.plot(well[0],well[1],'^w',ms=6,markeredgecolor='k')
    ax.text(well[0],well[1],well[2],color='w')
    

        
pos = ax.get_position().bounds + np.array([-.05,.15,.05,.15])
ax.set_position(pos)
ax.set_xticks([])
ax.set_yticks([])



ax2 = fig.add_axes((0,0,1,1))
ax2.set_axis_off()
pos = ax.get_position().extents
ax2.plot([pos[0],pos[0]],[.3,pos[3]],color='k',lw=4)
ax2.plot([pos[2],pos[2]],[.3,pos[3]],color='k',lw=4)

ax2.plot([pos[0],pos[2]],[.3,.3],color='k',lw=4)

ax2.plot([pos[0],pos[2]],[pos[3],pos[3]],color='k',lw=4)
ax2.plot([pos[0],pos[2]],[pos[1],pos[1]],color='k',lw=4)

ax2.set_xlim([0,1])
ax2.set_ylim([0,1])

leg_text = ['Residential/Commerical Well']

leg = [Line2D([0], [0], marker='^', color='w', markerfacecolor='w',markeredgecolor='k', markersize=6),
       Patch( facecolor='none', hatch='//',edgecolor='tab:blue'),
       Patch( facecolor='none', hatch='//',edgecolor=[.7,.7,.7]),
       Line2D([0], [0], marker='v', color='w', markerfacecolor='tab:orange', markersize=6),
       Line2D([0], [0], linestyle='-', color='tab:purple', lw=1.5)
       ]


ax2.legend(leg, leg_text,bbox_to_anchor=(.1, .42), loc='lower left',frameon=False)
ax2.text(.65,.4,'Site Map',fontsize=16,ha='center')
ax2.text(.65,.37,'Cascade Boise Olsky Landfill',fontsize=18,ha='center')
ax2.text(.65,.34,'Mexico, ME',fontsize=14,ha='center')

# fig.savefig(base_folder+'/map1.png',bbox_inches='tight',dpi=300)
fig.savefig(base_folder+'/map1.pdf')


#%% figure 2

# load monitoring well positions
mws = pd.read_csv(paths.data+'/waypoints/olsky.txt',names=['name','x','y'],delimiter=',',encoding='utf-8')

# load cell outlines
cell_1970 = gpd.read_file(paths.data+'/geo_files/olsky/1970_basin.gpkg')
cell_1971 = gpd.read_file(paths.data+'/geo_files/olsky/1971_basin.gpkg')
cell_1972 = gpd.read_file(paths.data+'/geo_files/olsky/1972_basin.gpkg')
cell_wood = gpd.read_file(paths.data+'/geo_files/olsky/wood_area.gpkg')
cell_elec = gpd.read_file(paths.data+'/geo_files/olsky/electro_area.gpkg')

pws = [[380.09 , 4933.745],
      [380.06,4933.6],
      [380.12,4933.59]] # estimated porewater sample locations 
   

soil1_x = 380 + np.array([.096,.0887,.0652,.0478,.1417,.1579,.1352])
soil1_y = 4933 + np.array([.7480,.6946,.6457,.6133,.5927,.6776,.7351])
soil1 =  shapely.Polygon(zip(soil1_x,soil1_y))

soil2_x = np.concat( (soil1_x[:4] -.002, 380 + np.array([.0223,.0534])))
soil2_y = np.concat( (soil1_y[:4] , 4933 + np.array([.6369,.7593])))
soil2 = shapely.Polygon(zip(soil2_x,soil2_y))
#%%
fig2 = pl.figure(2,figsize=[8.5,11])
fig2.clf()
ax = fig2.add_subplot(111)

ax.imshow(basemaps[1][0],extent=basemaps[1][1])
ax.set_xlim([380,380.2])
ax.set_ylim([4933.575,4933.775])

pos = ax.get_position().bounds + np.array([-.05,.1,.05,.1])
ax.set_position(pos)
ax.set_xticks([])
ax.set_yticks([])


for soil in [soil1,soil2]:
    spl.plot_polygon(soil,ax=ax,linewidth=2,facecolor='none',edgecolor='tab:purple',
                  add_points=False)

for mw in mws.iterrows():
    if mw[1]['name'].startswith('P'):
        continue
    ax.plot(mw[1].x/1000,mw[1].y/1000,'o',color=[.7,.7,.7],ms=4)
    
    if mw[1]['name'].endswith('D'):
        ax.text(mw[1].x/1000,mw[1].y/1000-.002,mw[1]['name'],color='w',va='top')
    else:
        ax.text(mw[1].x/1000,mw[1].y/1000,mw[1]['name'],color='w')




for i,cell in enumerate([cell_1970,cell_1971,cell_1972,cell_wood,cell_elec]):
    x,y = cell.iloc[0].geometry.exterior.xy
    x = np.array(x) / 1000
    y = np.array(y) / 1000
    poly = shapely.Polygon(zip(x,y))
    if i == 0:
        clr = [.7,.7,.7]
    else:
        clr = 'tab:blue'
    spl.plot_polygon(poly,ax=ax,hatch='//',linewidth=1.5,facecolor='none',edgecolor=clr,
                     add_points=False,)
    


for i,pw in enumerate(pws):
    ax.plot(pw[0],pw[1],'v',color='tab:orange',ms=3)
    ax.text(pw[0]+.001,pw[1],'PW-0{}'.format(i+1),color='tab:orange',va='center')


ax2 = fig2.add_axes((0,0,1,1))
ax2.set_axis_off()
pos = ax.get_position().extents
ax2.plot([pos[0],pos[0]],[.03,pos[3]],color='k',lw=4)
ax2.plot([pos[2],pos[2]],[.03,pos[3]],color='k',lw=4)

ax2.plot([pos[0],pos[2]],[.03,.03],color='k',lw=4)

ax2.plot([pos[0],pos[2]],[pos[3],pos[3]],color='k',lw=4)
ax2.plot([pos[0],pos[2]],[pos[1],pos[1]],color='k',lw=4)

ax2.set_xlim([0,1])
ax2.set_ylim([0,1])


leg_text = ['Historic Monitoring Wells',
            'Waste Cell',
            'Excavated Waste Cell',
            'Proposed Porewater Sampling',
            'Proposed Soil Sample Area',
            ]
leg = [Line2D([0], [0], marker='o', color='w', markerfacecolor=[.7,.7,.7], markersize=6),
       Patch( facecolor='none', hatch='//',edgecolor='tab:blue'),
       Patch( facecolor='none', hatch='//',edgecolor=[.7,.7,.7]),
       Line2D([0], [0], marker='v', color='w', markerfacecolor='tab:orange', markersize=6),
       Line2D([0], [0], linestyle='-', color='tab:purple', lw=1.5)
       ]
              


ax2.legend(leg, leg_text,bbox_to_anchor=(.1, .21), loc='lower left',frameon=False)
             
ax2.text(.65,.16,'Proposed Sampling',fontsize=16,ha='center')
ax2.text(.65,.13,'Cascade Boise Olsky Landfill',fontsize=18,ha='center')
ax2.text(.65,.1,'Mexico, ME',fontsize=14,ha='center')


fig2.savefig(base_folder+'/map2.pdf')
