# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 08:14:14 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'lookup'))

import paths
import argparse
import numpy as np
import pandas as pd
import matplotlib as pl

"""
looking at soil LTG stats
"""

gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_25NOV26.xlsx"
sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_LONG_25NOV26.xlsx"

gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')

#%%
rags = {'HFPO-DA' : 0.81,
       'PFBA': 36,
       'PFBS':110,     
       'PFHXA' :13,
       'PFHXS':0.47,
       'PFNA':4.6,
       'PFOA' : 17,
       'PFOS' :1,}

unique_locations = set(sl.SAMPLE_POINT_SEQ)
LTG_sample= []
compound = []
sites = []
for loc in unique_locations:
    data = sl[sl.SAMPLE_POINT_SEQ == loc]
    pos_rag = []
    for rag in rags.keys():
        dd = data[data.PARAMETER == rag]
        if np.any( dd.CONCENTRATION > rags[rag]):
            pos_rag.append(rag)

    if len(pos_rag) > 0:
        LTG_sample.append([loc,data.iloc[0].SITE_SEQ, pos_rag])
        compound.append(pos_rag)
        sites.append(data.iloc[0].SITE_SEQ)
#%%
num_soil_locations = len(unique_locations)
num_soil_locations_LTG = len(LTG_sample)
num_sites_with_soil = len(set(sl.SITE_SEQ))
num_sites_with_LTG = len(set(sites))
print('There are {} soil samples'.format(num_soil_locations))
print('There are {} soil samples that exceed LTG for at least one PFAS compound'.format(num_soil_locations_LTG))
print('There are {} sites with soil samples'.format(num_sites_with_soil))
print('There are {} sites that have a soil sample that exceeds LTG, {:.3}%'.format(num_sites_with_LTG, num_sites_with_LTG/num_sites_with_soil*100))
#%%
set_of_tuples = {tuple(item) for item in compound}



print('Number of soil locations with the specific combination of PFAS LTG exceedances')
for sets in set_of_tuples:
    n=0
    for i in compound:
        if i == list(sets):
            n += 1
    print('{}  {}'.format(sets , n))



#%% find which of the sites had GW exceedance

site_exceed = []
for site in set(sites):
    data = gw[(gw.SITE_SEQ == site) & (gw.PARAMETER == 'SUM OF 6 PFAS')]
    locs = set(data.SAMPLE_POINT_SEQ)
    loc_exceed = []
    for loc in locs:
        if np.any((data[data.SAMPLE_POINT_SEQ == loc].CONCENTRATION) > 20):
            loc_exceed.append(loc)
    if len(loc_exceed) > 0:
        site_exceed.append(len(loc_exceed))
    
#%%
num_LTG_site_with_sum6 = len(site_exceed)
print('There are {} sites with LTG exceedances which also have assocaited GW >20 sum6, {:.3}%'.format(num_LTG_site_with_sum6,  num_LTG_site_with_sum6/num_sites_with_LTG * 100))   

#%%
fig = pl.figure(1,figsize=[4,4])
fig.clf()
pl.hist(site_exceed,bins = np.arange(0,62))

pl.xlabel('Number of locations per site with sum6 > 20 ppt')
pl.ylabel('Number of sites')


fig.savefig(r'C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\refactor\site_specific\LD1600_report' + '/LTG_01.png',dpi=300)


#%%

mcls = {'PFOS': 4,
       'HFPO-DA': 10,
       'PFOA': 4,
       'PFNA': 10,
       'PFHXS': 10,
       }

site_exceed2 = []
site_compounds = []
all_comps = []
num_locs = []
for site in set(sites):
    data = gw[(gw.SITE_SEQ == site)]
    locs = set(data.SAMPLE_POINT_SEQ)
    num_locs.append(len(locs))
    loc_exceed = []
    for loc in locs:
        comp = []
        for mcl in mcls.keys():
            mcl_data = data[(data.SAMPLE_POINT_SEQ == loc) & (data.PARAMETER == mcl)] 
            if np.any(mcl_data.CONCENTRATION > mcls[mcl]):
                comp.append(mcl)
        if len(comp) > 0 :
            loc_exceed.append(loc)
            all_comps.append(comp)
    if len(loc_exceed) > 0:
        site_exceed2.append(len(loc_exceed))
#%%
num_gw_mcl = len(all_comps)
num_site_mcl = len(site_exceed2)
num_gw_loc = sum(num_locs)
print('There are {} GW locations associated with site with LTG exceedance'.format(num_gw_loc))
print('There are {} GW locations that exceed MCL, {:.3}%'.format(num_gw_mcl, num_gw_mcl/num_gw_loc * 100))
print('There are {} LTG sites with at least one GW MCL exceedance, {:.3}%'.format(num_site_mcl, num_site_mcl / num_sites_with_LTG * 100))


#%%
set_of_tuples = {tuple(item) for item in all_comps}


print('Number of GW locations with the specific combination of PFAS MCL exceedances')

for sets in set_of_tuples:
    n=0
    for i in all_comps:
        if i == list(sets):
            n += 1
    print(sets , n)
    
    