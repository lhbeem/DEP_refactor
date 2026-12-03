# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 14:25:49 2026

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



gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_25NOV26.xlsx"
gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
#%%

sum6 = gw[(gw.PARAMETER =='SUM OF 6 PFAS') & (gw.FILTER_SYSTEM == 'NO')]
sum6_filter = gw[(gw.PARAMETER =='SUM OF 6 PFAS') & (gw.FILTER_SYSTEM == 'YES')]

aa = set( sum6_filter[sum6_filter.CONCENTRATION == 0 ].SAMPLE_POINT_SEQ ) 

print('Filter_type == Yes and sum6 == 0')
print('Sample sequenece, number of samples at location')
for a in aa:
    bb = sum6_filter[sum6_filter.SAMPLE_POINT_SEQ == a].CONCENTRATION
    if np.all(bb == 0):
        print(a,len(bb))
    
    

    
#%%
aa  = set( sum6_filter[(sum6_filter.CONCENTRATION > 0) & (sum6_filter.CONCENTRATION < 20)].SAMPLE_POINT_SEQ )

print('Filter_type == Yes and sum6 non zero and <20')
print('All samples meet criteria')
print('Sample sequenece, number of samples at location')

for a in aa:
    bb = sum6_filter[sum6_filter.SAMPLE_POINT_SEQ == a].CONCENTRATION
    if np.all(bb < 20):
        print(a,len(bb))

print('First sample meet criteria')
print('Sample sequenece, number of samples at location')
for a in aa:
    bb = sum6_filter[sum6_filter.SAMPLE_POINT_SEQ == a].CONCENTRATION
    if bb.iloc[0] < 20:
        print(a,len(bb))
        
        
