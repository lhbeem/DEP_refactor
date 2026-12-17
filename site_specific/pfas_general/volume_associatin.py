# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 13:35:15 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'../../lookup'))
sys.path.append(base_folder)
# from all_figures import representative_concentration as rep
# import paths
# import argparse
import numpy as np
import pandas as pd
import tqdm
import pylab as pl

"""
investigate assocaition with spreading dates and spreading volumes 
"""


def representative_concentration(df,params=True):
     
    if params == True:
        use_params = set(df.PARAMETER)
    else:
        use_params = params
    
    unique_locations = set(df.SAMPLE_POINT_SEQ)
    rows = []
    
    for loc in tqdm.tqdm(unique_locations):
        loc_data2 = df[df.SAMPLE_POINT_SEQ == loc]
        for param in use_params:
            loc_data = loc_data2[loc_data2.PARAMETER == param]
            if len(loc_data) == 0:
                continue
            elif len(loc_data) == 1:
                row = loc_data.iloc[0]
            elif len(loc_data) > 1:
                row = loc_data.loc[loc_data.CONCENTRATION.idxmax()] 
            data = []
            for col in df.keys():
                data.append((col,row[col]))
            rows.append(dict(data))

    out_data = pd.DataFrame(rows)
    return out_data

#%%
gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_25NOV26.xlsx"
# sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_LONG_25NOV26.xlsx"

gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
# sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')


#%% basic stats
sum6 = representative_concentration(gw[gw.PARAMETER == 'SUM OF 6 PFAS'])

#%%

# how does a groundwater point get assigned a spreading volume?

vol_na = sum6.VOLUME_SPREAD_YD3.isna().sum()

sum6_w_vol = sum6.dropna(subset='VOLUME_SPREAD_YD3')

print('There are {} samples that are not associated with a spreading Volume'.format(vol_na))
print('This is {}/{} = {:.1f}% of samples'.format(vol_na , len(sum6) ,vol_na / len(sum6) * 100 ))


#%%

# sum6_w_vol = sum6_w_vol[~sum6_w_vol["VOLUME_SPREAD_YD3"].str.contains("?", na=False)]


vols = []
for vol in sum6_w_vol.VOLUME_SPREAD_YD3.to_list():
    if vol.endswith('?'):
        continue
    else:
        vols.append(int(vol))
# string_indices = sum6_w_vol.index[sum6_w_vol['VOLUME_SPREAD_YD3'].apply(lambda x: isinstance(x, str))].tolist()

#%%
# sum6_w_vol.VOLUME_SPREAD_YD3= sum6_w_vol.VOLUME_SPREAD_YD3.astype(int)
count, edge = np.histogram(np.array(vols))


fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
pl.bar(edge[1:],count)
pl.show()


