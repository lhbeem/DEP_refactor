# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 15:14:26 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'../../lookup'))

import paths
import argparse
import numpy as np
import geopandas as gpd
import pandas as pd
import pyproj 
import pylab as pl 


#%% load data




fields = gpd.read_file(paths.fields) # field polygons
gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_24NOV26.xlsx"
sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_LONG_24NOV26.xlsx"
gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')


#%% make geodataframe for each unqiue location
P = pyproj.Proj('epsg:26919')

x,y = P(gw.SAMPLE_POINT_LONGITUDE,gw.SAMPLE_POINT_LATITUDE)
df = gpd.GeoDataFrame(gw,geometry=gpd.points_from_xy(x,y),crs='epsg:26919')



#%%

num_locs = []
all_nums = []
for i in range(len(fields)):
    pt_in = gpd.sjoin(df,fields.iloc[[i]],predicate='within')
    
    if len(pt_in) > 1:
        samp_seq = set(pt_in.SAMPLE_POINT_SEQ)
        num_locs.append([set(pt_in.SITE_SEQ), samp_seq ])
        all_nums.append( len(samp_seq) )
    else:
        num_locs.append(0)
        all_nums.append(0)
''
all_nums = np.array(all_nums)       
        
#%%
# all_nums = []
# for i,num in enumerate(num_locs):
#     if isinstance(num,int):
#         all_nums.append(0)
#     else:
#         all_nums.append(num[2])
    

# all_nums = np.array(all_nums)

count,edge = np.histogram( all_nums, bins = [0,1,2,3,4,5,6,7,8] )

print(count)


#%% make figues

road =  gpd.read_file(paths.roads)

for index in np.nonzero(all_nums == 7)[0]:
    fig = pl.figure(1)
    fig.clf()
    ax = fig.add_subplot(111)
    field = fields.iloc[[index]]
    field.plot(ax=ax, facecolor="None")
    ROI = field.geometry 
    
    
    road =  gpd.read_file(paths.roads, mask=ROI)
    
    ii = num_locs[index][1]
    for i in ii:
        point = df[df.SAMPLE_POINT_SEQ == i].iloc[[0]]
        point.plot(ax=ax,color='tab:green')
    road.plot(ax=ax)
    ax.set_title(str(list(num_locs[index][0])[0]))
    break
    
    



        
        