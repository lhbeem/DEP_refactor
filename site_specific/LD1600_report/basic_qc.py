# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 11:58:05 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'lookup'))

import paths
import argparse
import numpy as np
import geopandas as gpd
import pandas as pd

'''
general qc
'''



# sites without positions

gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_NOV26.xlsx"
sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_NOV26.xlsx"

gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
# sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')


nopos = gw[gw.SAMPLE_POINT_LATITUDE.isna()]
nopos_seq = set(nopos.SAMPLE_POINT_SEQ)
nopos_name = set(nopos.SAMPLE_POINT_NAME)


egad = gpd.read_file(paths.egad_samples)
#%%
locs = []
loc2 =[]
for name in nopos_name:
    nn = egad[egad.FEATURE_NA == name]
    if len(nn) > 0:
        locs.append( [nn.FEATURE_NA.tolist()[0] , nn.EGAD_SITE_.tolist()[0]] )
    else:
        loc2.append( name )



filename = base_folder+'/locations_with_gis_pos.txt'
with open(filename, 'w') as file:
    file.write('There are {} locations without positins in the LD1600 database\n'.format(len(nopos_name)))
    file.write('There are {} locations with positions in GIS\n\n'.format(len(locs)))
    for loc in locs:
        file.write('{:30}{:}\n'.format(loc[0],loc[1]))
    
filename2 = base_folder+'/locations_no_gis_pos.txt'
with open(filename2, 'w') as file:
    file.write('There are {} locations without positins in the LD1600 database\n'.format(len(nopos_name)))
    file.write('There are {} locations with no positions in GIS\n\n'.format(len(loc2)))
    for loc in loc2:
        file.write(loc+'\n')





