# -*- coding: utf-8 -*-
"""
Created on Tue Oct 20 09:41:24 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'../../lookup'))


import numpy as np
import pandas as pd
import geopandas as gpd

import geopandas as gpd
import matplotlib.pylab as pl



def sample_date_table (data,mw_names):
    # data dataFrame
    # mw_names is a list of strings

    MW = data[data.SAMPLE_POINT_NAME.isin(mw_names)]
    dates = list(set(MW.SAMPLE_DATE))
    dates.sort()
    col = ['Well']
    for date in dates:
        col.append(date.strftime('%Y-%m-%d'))
    table = pd.DataFrame(columns = col)

    for name in mw_names:
        loc_data = MW[MW.SAMPLE_POINT_NAME == name]
        
        date_check = []
        for i,date in enumerate(dates):
            if date in loc_data.SAMPLE_DATE.tolist():
                date_check.append('X')
            else:
                date_check.append('')
        table.loc[len(table)] = [name] + date_check
    
    return table


def concentration_table(data,mw_names,save_folder,filename):
     MW = data[data.SAMPLE_POINT_NAME.isin(mw_names)]
     compounds = list(set(MW.PARAMETER))
     dates = list(set(MW.SAMPLE_DATE))
     dates.sort()
     print(dates)
     col = ['Compound'] + mw_names
     for d in dates:

         MW_date = MW[MW.SAMPLE_DATE == d]
         table = pd.DataFrame(columns = col)
         for compound in compounds:
             mw_comp = MW_date[MW_date.PARAMETER == compound]
             cons = []
             for name in mw_names:
                 con = mw_comp[mw_comp.SAMPLE_POINT_NAME == name ]
                 if len(con) == 0:
                     cons.append('')
                 else:
                     if con.iloc[0].CONCENTRATION > 0:
                         cons.append(con.iloc[0].CONCENTRATION)
                     else:
                         cons.append('-')
            
             table.loc[len(table)] = [compound] + cons
                 
         fig = pl.figure(1)
         fig.clf()
         ax = fig.add_subplot(111)
         
         ax.axis('off')
         tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
         tbl.auto_set_font_size(False)
         tbl.set_fontsize(8)
         tbl.auto_set_column_width(col=[0]) 
         fig.savefig(save_folder+'/{}_{}_results.pdf'.format(filename, d.strftime('%Y_%m_%d')),bbox_inches='tight')
     


#%%
data = gpd.read_file(r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\common\limington_.xlsx",
                     layer='Data')

#%%
locs = list(set(data.SAMPLE_POINT_SEQ))
locs.sort()
table = pd.DataFrame(columns = ['Location', '# of smaples'])


for loc in locs:
    samps = data[data.SAMPLE_POINT_SEQ == loc]
    table.loc[len(table)] = [samps.iloc[0].SAMPLE_POINT_NAME, len(set(samps.SAMPLE_DATE)) ]

fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')

fig.savefig(base_folder+'/00_basic_stats.pdf',bbox_inches='tight')




#%% BW301 is perhaps closest to where a new well would be drilled


BW301 = data[data.SAMPLE_POINT_NAME == 'BW-301']

compounds = set(BW301.PARAMETER)


dates = list(set(BW301.SAMPLE_DATE))
dates.sort()

col = ['Compound']

# chemistry analized on following dates
# remove/comment out line below to do all dates
dates = [dates[i] for i in [1,6,10,11]]
for date in dates:
    col.append(date.strftime('%Y-%m-%d'))


table = pd.DataFrame(columns = col)

for compound in compounds:
    samps = BW301[BW301.PARAMETER == compound]
    cons = []
    for i,date in enumerate(dates):
        con = samps[samps.SAMPLE_DATE == date]
        if len(con) == 0:
            cons.append('')
        else:
            cons.append(con.CONCENTRATION.iloc[0])
    table.loc[len(table)] = [compound] + cons
    
fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')

fig.savefig(base_folder+'/01_BW301_Sampling.pdf',bbox_inches='tight')


#%% what date was each MW-1* and MW-2* sampled


mw_names = ['MW-109','MW-108','MW-106','MW-107','MW-102',
            'MW-116','MW-114','MW-110','MW-113','MW-206',
            'MW-204','MW-207','MW-203']
MW = data[data.SAMPLE_POINT_NAME.isin(mw_names)]

dates = list(set(MW.SAMPLE_DATE))
dates.sort()
col = ['Well']
for date in dates:
    col.append(date.strftime('%Y-%m-%d'))

table = pd.DataFrame(columns = col)

for name in mw_names:
    loc_data = MW[MW.SAMPLE_POINT_NAME == name]
    
    date_check = []
    for i,date in enumerate(dates):
        if date in loc_data.SAMPLE_DATE.tolist():
            date_check.append('X')
        else:
            date_check.append('')
    table.loc[len(table)] = [name] + date_check


fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')

fig.savefig(base_folder+'/02_MW100s_200s_Sample_dates.pdf',bbox_inches='tight')

#%%
mw_names = ['BW-301','BW-302','BW-303',]

MW = data[data.SAMPLE_POINT_NAME.isin(mw_names)]

dates = list(set(MW.SAMPLE_DATE))
dates.sort()
col = ['Well']
for date in dates:
    col.append(date.strftime('%Y-%m-%d'))

table = pd.DataFrame(columns = col)

for name in mw_names:
    loc_data = MW[MW.SAMPLE_POINT_NAME == name]
    
    date_check = []
    for i,date in enumerate(dates):
        if date in loc_data.SAMPLE_DATE.tolist():
            date_check.append('X')
        else:
            date_check.append('')
    table.loc[len(table)] = [name] + date_check


fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')

fig.savefig(base_folder+'/02_BW300s_Sample_dates.pdf',bbox_inches='tight')
concentration_table(data,mw_names,base_folder,'14_BW')




#%% concentrations for MW100s sample dates
mw_names = ['MW-102','MW-106','MW-107','MW-108','MW-109',
            'MW-110','MW-113','MW-114','MW-116']

mw100s = data[data.SAMPLE_POINT_NAME.isin(mw_names)]

MW1_dates = [dates[i] for i in [0,2,4]]
compounds = list(set(mw100s.PARAMETER))


col = ['Compound'] + mw_names
table = pd.DataFrame(columns = col)

for yr in ['2001','2002','2006']:
    if yr == '2001':
        ii = 0
    elif yr == '2002':
        ii = 1
    else:
        ii = 2
    mw100_date = mw100s[mw100s.SAMPLE_DATE == MW1_dates[ii]]
    table = pd.DataFrame(columns = col)
    for compound in compounds:
        mw_comp = mw100_date[mw100_date.PARAMETER == compound]
        cons = []
        for name in mw_names:
            con = mw_comp[mw_comp.SAMPLE_POINT_NAME == name ]
            if len(con) == 0:
                cons.append('')
            else:
                if con.iloc[0].CONCENTRATION > 0:
                    cons.append(con.iloc[0].CONCENTRATION)
                else:
                    cons.append('-')
       
        table.loc[len(table)] = [compound] + cons
            
    fig = pl.figure(1)
    fig.clf()
    ax = fig.add_subplot(111)
    
    ax.axis('off')
    tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.auto_set_column_width(col=[0]) 
    fig.savefig(base_folder+'/03_MW100s_{}_results.pdf'.format(yr),bbox_inches='tight')


#%% concentrations for MW200s sample dates
mw_names = ['MW-203','MW-204','MW-206','MW-207']

mw200s = data[data.SAMPLE_POINT_NAME.isin(mw_names)]

MW2_dates = [dates[i] for i in [1,2,3,4]]
compounds = list(set(mw200s.PARAMETER))


col = ['Compound'] + mw_names
table = pd.DataFrame(columns = col)

for yr in ['2001','2002','2003','2006']:
    if yr == '2001':
        ii = 0
    elif yr == '2002':
        ii = 1
    elif yr == '2003':
        ii = 2
    else:
        ii = 3
    mw200_date = mw200s[mw200s.SAMPLE_DATE == MW2_dates[ii]]
    table = pd.DataFrame(columns = col)
    for compound in compounds:
        mw_comp = mw200_date[mw200_date.PARAMETER == compound]
        cons = []
        for name in mw_names:
            con = mw_comp[mw_comp.SAMPLE_POINT_NAME == name ]
            if len(con) == 0:
                cons.append('')
            else:
                if con.iloc[0].CONCENTRATION > 0:
                    cons.append(con.iloc[0].CONCENTRATION)
                else:
                    cons.append('-')
       
        table.loc[len(table)] = [compound] + cons
            
    fig = pl.figure(1)
    fig.clf()
    ax = fig.add_subplot(111)
    
    ax.axis('off')
    tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.auto_set_column_width(col=[0]) 
    fig.savefig(base_folder+'/04_MW200s_{}_results.pdf'.format(yr),bbox_inches='tight')

    

#%% OW wells
# sample data  table
mw_names = ['OW-302','OW-303','OW-304','OW-305','OW-306',
            'OW-307','OW-308','OW-309','OW-310','OW-311']


table = sample_date_table(data, mw_names)

fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
fig.savefig(base_folder+'/07_OW300s_Sample_dates.pdf',bbox_inches='tight')


concentration_table(data,mw_names,base_folder,'07_OW300s')


#%% IM wells
mw_names = ['IW-304','IW-305','IW-306','IW-307','IW-401',
'IW-402','IW-408','IW-409','IW-410','IW-411']

table = sample_date_table(data, mw_names)

fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
fig.savefig(base_folder+'/08_IMwells_Sample_dates.pdf',bbox_inches='tight')

concentration_table(data,mw_names,base_folder,'08_IMwells')



#%% ss Wells
mw_names =['SS-1','SS-2','SS-3','SS-4']
table = sample_date_table(data, mw_names)
fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
fig.savefig(base_folder+'/09_SS_Sample_dates.pdf',bbox_inches='tight')

concentration_table(data,mw_names,base_folder,'09_SS')


#%% Main well results



for name in ['LIMINGTON ACADEMY TRUST', 'LIMINGTON ACADEMY WELL ASSOCIATION']:
    
    loc_data = data[data.SAMPLE_POINT_NAME == name]
    
    dates = list(set(loc_data.SAMPLE_DATE))
    dates.sort()
    compounds = list(set(loc_data.PARAMETER))
        
    col = ['Compound']
    for date in dates:
        col.append(date.strftime('%Y-%m-%d'))
    table = pd.DataFrame(columns = col)
    
    for compound in compounds:
        mw_comp = loc_data[loc_data.PARAMETER == compound]
        cons = []
        for date in dates:
            con = mw_comp[mw_comp.SAMPLE_DATE == date ]
            if len(con) == 0:
                cons.append('')
            else:
                if con.iloc[0].CONCENTRATION > 0:
                    cons.append(con.iloc[0].CONCENTRATION)
                else:
                    cons.append('-')
       
        table.loc[len(table)] = [compound] + cons
    
    
    
    fig = pl.figure(1)
    fig.clf()
    ax = fig.add_subplot(111)
    
    ax.axis('off')
    tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(3)
    tbl.auto_set_column_width(col=[0])
    
    
    for i in range(1,table.shape[1]):
        tbl[0,i].get_text().set_rotation(90)
    for i in range(0,table.shape[1]):
        tbl[0,i].set_height(.23)
    

    fig.savefig(base_folder+'/05_{}_results.pdf'.format(name),bbox_inches='tight')
                
                
#%% rediential wells 
mw_names = ['BLAKE', 'BRALEY', 'BRUME & PATTEN -  FRMRLY MOWATT','CONGREGATIONAL CHURCH',
            'H B EMERY SCHOOL','HUNTRESS','KELLY','MORRISON', "LOCKE'S GARAGE", 'PALMER',
            'SAULLE-BEDRK WELL','TERRAY',]
table = sample_date_table(data, mw_names)
fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
fig.savefig(base_folder+'/20_domestic_dates.pdf',bbox_inches='tight')

concentration_table(data,mw_names,base_folder,'20_domestic')



#%% residential with postiive detections
mw_names = ['H B EMERY SCHOOL','KELLY','BRALEY']

table = sample_date_table(data, mw_names)
fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.axis('off')
tbl = ax.table(cellText=table.values, colLabels=table.columns, loc='center',cellLoc='center')
fig.savefig(base_folder+'/21_domestic_dates.pdf',bbox_inches='tight')

concentration_table(data,mw_names,base_folder,'21_domestic')