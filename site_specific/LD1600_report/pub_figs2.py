# -*- coding: utf-8 -*-
"""
Created on Wed Dec  9 13:38:57 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'../../lookup'))

import numpy as np
import matplotlib.pylab as pl
# from matplotlib.lines import Line2D
import matplotlib.patches as mpatches
import pandas as pd
# import geopandas as gpd
# import math 
import pyproj
# from pypdf import PdfWriter
# import glob
import tqdm
import time

time0 = time.time()


''' 
LD1600 Report publication Figures
'''

pl.rcParams.update({
    "font.family": "sans-serif",          # Generic family: 'sans-serif', 'serif', 'monospace'
    "font.sans-serif": ["Arial"],         # Specific font(s) to prioritize
    "font.size": 12,                      # Base font size in points
    "axes.titlesize": 12,                 # Title font size
    "axes.labelsize": 12,                 # X and Y axis label size
    "xtick.labelsize": 12,                # X tick label size
    "ytick.labelsize": 12,                # Y tick label size
    "legend.fontsize": 12                 # Legend text size
})



class hot_colors:
    yellow = '#ffffb2'
    lighter_orange = '#fed976'
    light_orange = '#feb24c'
    orange = '#fd8d3c'
    dark_orange= '#fc4e2a'
    red = '#e31a1c'
    maroon = '#b10026'
    lightgreen = '#94ca97'
    lightblue = '#6e96fa'



class palette:
    blue = '#557fba'
    red = '#bf5550'
    green = '#99bb62'
    purple = '#82649f'
    orange = '#d4a359'

class pie_color:
    nd = palette.blue
    lt20 = palette.blue
    bt20_100 = hot_colors.yellow
    bt100_1k = hot_colors.orange
    gt1k = hot_colors.red


class avg_color:
    longSA = '#6e96fa'
    shortSA = '#a1bdfb'
    preSA = '#cddafd'
    longCA = '#94ca97'
    shortCA = '#c2e1c4'
    preCA = '#e4f0e5'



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




P = pyproj.Proj('EPSG:26919')

save_folder = base_folder +'/pub_figs2'

#%% load data

gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_25NOV26.xlsx"
gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')

sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_LONG_25NOV26.xlsx"
sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')


#%%  sort data
pie_data = representative_concentration(gw[gw.PARAMETER == 'SUM OF 6 PFAS'])



#%% publication pie charts
colors =  [pie_color.gt1k,pie_color.bt100_1k,pie_color.bt20_100,pie_color.lt20,pie_color.nd]

leg_text = ['Non-Detect',
            'Between Non-Detect and 20 ppt',
            'Between 20 and 100 ppt',
            'Between 100 and 1,000 ppt',
            '1,000 ppt and Greater']



titles = ['all','sludge','septage','amended']

leg = [mpatches.Patch( facecolor=pie_color.nd, hatch='//',edgecolor='white'),
       mpatches.Patch( facecolor=pie_color.lt20,),
       mpatches.Patch( facecolor=pie_color.bt20_100, ),
       mpatches.Patch( facecolor=pie_color.bt100_1k, ),
       mpatches.Patch( facecolor=pie_color.gt1k, )]

nn = 0
for types in [set(gw.SITE_TYPE),['SLUDGE','CLASS A'], ['SEPTAGE'], ['LANDFILL']]:
    pie_data_sub = pie_data[pie_data.SITE_TYPE.isin(types)]
    wedge_size = [len(pie_data_sub[pie_data_sub.CONCENTRATION >= 1000]),
                  len(pie_data_sub[(pie_data_sub.CONCENTRATION < 1000) & (pie_data_sub.CONCENTRATION >= 100)]),
                  len(pie_data_sub[(pie_data_sub.CONCENTRATION < 100) & (pie_data_sub.CONCENTRATION >=20)]),
                  len(pie_data_sub[(pie_data_sub.CONCENTRATION < 20)  & (pie_data_sub.CONCENTRATION > 0)]),
                  len(pie_data_sub[pie_data_sub.CONCENTRATION == 0])
                  ]

    percent = np.round(np.array(wedge_size) / len(pie_data_sub) * 100).astype(int)
    labels = []
    for per in percent:
        labels.append('{}%'.format(per))

    fig = pl.figure(1,figsize=[8,5])
    fig.clf()
    ax = fig.add_subplot(111)
    wedges,texts, *_ = ax.pie(wedge_size,labels=labels,colors=colors, startangle = 90,wedgeprops = {'edgecolor':'w'})
    
    if nn == 3: # move overlapping percentage label
        x, y = texts[0].get_position()
        texts[0].set_position((x + 0.1, y ))
    elif nn == 2:
        x, y = texts[0].get_position()
        texts[0].set_position((x + 0.1, y ))
        
    hatches = ['','','','','//']
    for wedge, hatch in zip(wedges, hatches):
        wedge.set_hatch(hatch)
    ax.legend(leg, leg_text,bbox_to_anchor=(1.05, 0.5), loc='center left',frameon=False)
    
    fig.savefig(save_folder + '/pie_chart_{}.png'.format(titles[nn]),bbox_inches='tight',dpi=300)
    nn += 1
    pl.close(fig)
#%% Teirs total PFAS
T1 = representative_concentration(gw[(gw.SITE_TIER == 'TIER I') & (gw.PARAMETER == 'TOTAL_PFAS')])
T2 = representative_concentration(gw[(gw.SITE_TIER == 'TIER II')& (gw.PARAMETER == 'TOTAL_PFAS')])
T3 = representative_concentration(gw[(gw.SITE_TIER == 'TIER III')& (gw.PARAMETER == 'TOTAL_PFAS')])
T4 = representative_concentration(gw[(gw.SITE_TIER == 'TIER IV')& (gw.PARAMETER == 'TOTAL_PFAS')])
TA = representative_concentration(gw[(gw.SITE_TIER.isin(['CLASS A', 'TIER NA'])) & (gw.PARAMETER == 'TOTAL_PFAS')])


#%%
T1_sl = representative_concentration(sl[(sl.SITE_TIER == 'TIER I') & (sl.PARAMETER == 'TOTAL_PFAS')])
T2_sl = representative_concentration(sl[(sl.SITE_TIER == 'TIER II')& (sl.PARAMETER == 'TOTAL_PFAS')])
T3_sl = representative_concentration(sl[(sl.SITE_TIER == 'TIER III')& (sl.PARAMETER == 'TOTAL_PFAS')])
T4_sl = representative_concentration(sl[(sl.SITE_TIER == 'TIER IV')& (sl.PARAMETER == 'TOTAL_PFAS')])
TA_sl = representative_concentration(sl[(sl.SITE_TIER.isin(['CLASS A', 'TIER NA'])) & (sl.PARAMETER == 'TOTAL_PFAS')])

    
#%% TIERS median concentrations for gw and soil on separate figures with maximum concentration text

n_T1 = len(T1[T1.CONCENTRATION > 0])
n_T2 = len(T2[T2.CONCENTRATION > 0])
n_T3 = len(T3[T3.CONCENTRATION > 0])
n_T4 = len(T4[T4.CONCENTRATION > 0])
n_TA = len(TA[TA.CONCENTRATION > 0])
       

n_T1s = len(T1_sl[T1_sl.CONCENTRATION > 0])
n_T2s = len(T2_sl[T2_sl.CONCENTRATION > 0])
n_T3s = len(T3_sl[T3_sl.CONCENTRATION > 0])
n_T4s = len(T4_sl[T4_sl.CONCENTRATION > 0])
n_TAs = len(TA_sl[TA_sl.CONCENTRATION > 0])

     

xtick = ['Tier I\n', 'Tier II','Tier III','Tier IV','Tier NA']
                  
# xtick1 = ['Tier I\nn={:,}'.format(n_T1), 'Tier II\nn={:,}'.format(n_T2),
#          'Tier III\nn={:,}'.format(n_T3), 'Tier IV\nn={:,}'.format(n_T4),
#          'Tier NA\nn={:,}'.format(n_TA),]
# xtick2 = ['Tier I\nn={:,}'.format(n_T1s), 'Tier II\nn={:,}'.format(n_T2s),
#          'Tier III\nn={:,}'.format(n_T3s), 'Tier IV\nn={:,}'.format(n_T4s),
#          'Tier NA\nn={:,}'.format(n_TAs),]






bars_gw = []
for data in [T1,T2,T3,T4,TA]:
    bars_gw.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    

bars_sl = []
for data in [T1_sl,T2_sl,T3_sl,T4_sl,TA_sl]:
    bars_sl.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    

## teirs as individual soil and gw figures 


fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(111)
ax.bar(xtick,bars_gw,color=hot_colors.lightblue)

for label in ax.get_xticklabels():
    label.set_fontweight('bold')


for i,txt in enumerate([n_T1,n_T2,n_T3,n_T4,n_TA,]):
    ax.text(i,-1.28,'n={:,}'.format(txt),fontsize=9,ha='center')
    
ax.set_ylabel('Median Total PFAS Groundwater Concentration (ng/L;ppt)',fontweight='bold')
for i,(bar,data) in enumerate(zip( bars_gw,[T1,T2,T3,T4,TA] )):
    ax.text(i,16*1.075,'{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')
ax.text(-1,16*1.07,'Max =',va='top')
ax.set_ylim([0,16])
fig.savefig(save_folder+'/tier_median_gw.png',bbox_inches='tight',dpi=300)


fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)
ax.bar(xtick,bars_sl,color=hot_colors.lightgreen)


for label in ax.get_xticklabels():
    label.set_fontweight('bold')


for i,txt in enumerate([n_T1s,n_T2s,n_T3s,n_T4s,n_TAs,]):
    ax.text(i,-1.6,'n={:,}'.format(txt),fontsize=9,ha='center')

ax.set_ylabel('Median Total PFAS Soil Concentration (ng/g;ppb)',fontweight='bold')

for i,(bar,data) in enumerate(zip( bars_sl,[T1_sl,T2_sl,T3_sl,T4_sl,TA_sl] )):
    ax.text(i,23*1.075, '{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')
ax.text(-1,23*1.07,'Max =',va='top')
ax.set_ylim([0,23])

fig.savefig(save_folder+'/tier_median_sl.png',bbox_inches='tight',dpi=300)

#%% site type : on one figure median gw and sl
gw_bar = representative_concentration(gw[gw.PARAMETER == 'TOTAL_PFAS'])
sl_bar = representative_concentration(sl[sl.PARAMETER == 'TOTAL_PFAS'])
#%%
n_gw = []
n_sl = []


bars_gw = []
maxs_gw = []
bars_sl = []
maxs_sl = []
for types in [['SLUDGE','CLASS A'], ['SEPTAGE'], ['LANDFILL']]:
    gw_type = gw_bar[gw_bar.SITE_TYPE.isin(types)]
    bars_gw.append(gw_type[gw_type.CONCENTRATION > 0].CONCENTRATION.median())    
    maxs_gw.append(gw_type[gw_type.CONCENTRATION > 0].CONCENTRATION.max())  
    n_gw.append(len(gw_type[gw_type.CONCENTRATION > 0]))
    
    
    sl_type = sl_bar[sl_bar.SITE_TYPE.isin(types)]
    bars_sl.append(sl_type[sl_type.CONCENTRATION > 0].CONCENTRATION.median())    
    maxs_sl.append(sl_type[sl_type.CONCENTRATION > 0].CONCENTRATION.max()) 
    n_sl.append(len(sl_type[sl_type.CONCENTRATION > 0]))

# xtick1 = ['Sludge\nn={:,}'.format(n_gw[0]),'Septage\nn={}'.format(n_gw[1]),'Landfill\nn={}'.format(n_gw[2])]
# xtick2 = ['Sludge\nn={:,}'.format(n_sl[0]),'Septage\nn={}'.format(n_sl[1]),'Landfill\nn={}'.format(n_sl[2])]

xtick = ['Sludge\n','Septage','Landfill']






fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(121)
ax.bar(xtick,bars_gw,color=hot_colors.lightblue)
ax.set_ylabel('Median Total PFAS Groundwater Concentration (ng/L;ppt)',fontweight='bold')
for i,mx in enumerate(maxs_gw):
    ax.text(i,8*1.07,'{:,}'.format(round(mx)),ha='center',va='top')
ax.set_ylim([0,8])
ax.text(-1,8*1.07,'Max =',va='top')
for label in ax.get_xticklabels():
    label.set_fontweight('bold')

for i,txt in enumerate(n_gw):
    ax.text(i,-.65,'n={:,}'.format(txt),fontsize=9,ha='center')


ax = fig.add_subplot(122)
ax.bar(xtick,bars_sl,color=hot_colors.lightgreen)

for label in ax.get_xticklabels():
    label.set_fontweight('bold')
ax.set_ylabel('Median Total PFAS Soil Concentration (ng/g;ppb)',fontweight='bold')

for i,mx in enumerate( maxs_sl):
    ax.text(i,25*1.07, '{:,}'.format(round(mx)),ha='center',va='top')

for i,txt in enumerate(n_sl):
    ax.text(i,-2.11,'n={:,}'.format(txt),fontsize=9,ha='center')


    
ax.set_ylim([0,25])

fig.savefig(save_folder+'/type_median_gw_sl.png',bbox_inches='tight',dpi=300)


#%% 

sludge = gw_bar[gw_bar.SITE_TYPE.isin(['SLUDGE','CLASS A'])]
sludge = sludge[sludge.CONCENTRATION > 0]
print('number of all >0 samples:',len(sludge))
print('median:',sludge.CONCENTRATION.median())
print('max:',sludge.CONCENTRATION.max())
sludge2 = sludge[~((sludge.LICENSEE == 'Kennebec Sanitary TD') & (sludge.CONCENTRATION > 2800))]
print('no smaples with high Kennebec removed:',len(sludge2))
print('median:',sludge2.CONCENTRATION.median())
print('max:',sludge2.CONCENTRATION.max())
sludge3 = sludge2[~((sludge2.LICENSEE.isna()) & (sludge2.CONCENTRATION > 2800)) ]
print('number after high Nans removed:',len(sludge3))
print('median:',sludge3.CONCENTRATION.median())
print('max:',sludge3.CONCENTRATION.max())
#%%
sludge = sl_bar[sl_bar.SITE_TYPE.isin(['SLUDGE','CLASS A'])]
sludge = sludge[sludge.CONCENTRATION > 0]
print('number of all >0 samples:',len(sludge))
print('median:',sludge.CONCENTRATION.median())
print('max:',sludge.CONCENTRATION.max())
sludge2 = sludge[~((sludge.LICENSEE == 'Kennebec Sanitary TD') & (sludge.CONCENTRATION > 0))]
print('no smaples with high Kennebec removed:',len(sludge2))
print('median:',sludge2.CONCENTRATION.median())
print('max:',sludge2.CONCENTRATION.max())
sludge3 = sludge2[~((sludge2.LICENSEE.isna()) & (sludge2.CONCENTRATION > 0)) ]
print('number after high Nans removed:',len(sludge3))
print('median:',sludge3.CONCENTRATION.median())
print('max:',sludge3.CONCENTRATION.max())

#%%
lf = sl_bar[sl_bar.SITE_TYPE.isin(['LANDFILL'])]
lf = lf[lf.CONCENTRATION > 0]
len(lf)