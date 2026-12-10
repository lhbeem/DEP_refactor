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

save_folder = base_folder +'/pub_figs'

#%% load data

gw_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_GW_DATA_LONG_25NOV26.xlsx"
# sl_data_path = r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\LD1600_report\PFAS_SL_DATA_LONG_25NOV26.xlsx"

gw = pd.read_excel(gw_data_path,sheet_name='Sheet 1')
# sl = pd.read_excel(sl_data_path,sheet_name='Sheet 1')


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

#%%
params_pfas_class = ['TOTAL PFCA Precursors','TOTAL Short-Chain PFCAs','TOTAL Long-Chain PFCAs',
                     'TOTAL PFSA Precursors','TOTAL Short-Chain PFSAs','TOTAL Long-Chain PFSAs',]

sludge = representative_concentration(gw[gw.SITE_TYPE == 'SLUDGE'], params_pfas_class)
landfill = representative_concentration(gw[gw.SITE_TYPE == 'LANDFILL'], params_pfas_class)
#remove monitoring wells 
landfill =landfill[landfill.SAMPLE_POINT_TYPE != 'MONITORING WELL']

septage = representative_concentration(gw[gw.SITE_TYPE == 'SEPTAGE'], params_pfas_class)


sludge_sl = representative_concentration(sl[sl.SITE_TYPE == 'SLUDGE'], params_pfas_class)
landfill_sl = representative_concentration(sl[sl.SITE_TYPE == 'LANDFILL'], params_pfas_class)
septage_sl = representative_concentration(sl[sl.SITE_TYPE == 'SEPTAGE'], params_pfas_class)

n_sludge = len(set(sludge.SAMPLE_POINT_SEQ))
n_landfill = len(set(landfill.SAMPLE_POINT_SEQ))
n_septage = len(set(septage.SAMPLE_POINT_SEQ))


bar_x = ['Sludge\nn = {}'.format(n_sludge), 'Landfill\nn = {}'.format(n_landfill),
         'Septage\nn = {}'.format(n_septage)]

bar_data = []

for param in params_pfas_class:
    bar_data.append( [ sludge[sludge.PARAMETER == param].CONCENTRATION.mean(),
                       landfill[landfill.PARAMETER == param].CONCENTRATION.mean(),
                       septage[septage.PARAMETER == param].CONCENTRATION.mean(),
                       ])

bar_data = np.array(bar_data)

fig = pl.figure(1)
fig.clf()
pl.bar(bar_x,bar_data[0],color = avg_color.preCA,label= 'Precursor PFCA')
pl.bar(bar_x,bar_data[1],bottom = bar_data[0],color = avg_color.shortCA,label= 'Short-Chain PFCA')
pl.bar(bar_x,bar_data[2],bottom = np.sum(bar_data[:2,:],axis=0),color = avg_color.longCA,label= 'Long-Chain PFCA')
pl.bar(bar_x,bar_data[3],bottom = np.sum(bar_data[:3,:],axis=0),color = avg_color.preSA,label= 'Precursor PFSA')
pl.bar(bar_x,bar_data[4],bottom = np.sum(bar_data[:4,:],axis=0),color = avg_color.shortSA,label= 'Short-Chain PFSA')
pl.bar(bar_x,bar_data[5],bottom = np.sum(bar_data[:5,:],axis=0),color = avg_color.longSA,label= 'Long-Chain PFSA')

pl.legend(reverse=True)



fig.savefig(save_folder+'/concentration_bar_gw.pdf',bbox_inches='tight')

#%% average soil by site type : Stackage bar average soil

n_sludge_sl = len(set(sludge_sl.SAMPLE_POINT_SEQ))
n_landfill_sl = len(set(landfill_sl.SAMPLE_POINT_SEQ))
n_septage_sl = len(set(septage_sl.SAMPLE_POINT_SEQ))


bar_x = ['Sludge\nn = {}'.format(n_sludge_sl), 'Landfill\nn = {}'.format(n_landfill_sl),
         'Septage\nn = {}'.format(n_septage_sl)]

bar_data = []

for param in params_pfas_class:
    bar_data.append( [ sludge_sl[sludge_sl.PARAMETER == param].CONCENTRATION.mean(),
                       landfill_sl[landfill_sl.PARAMETER == param].CONCENTRATION.mean(),
                       septage_sl[septage_sl.PARAMETER == param].CONCENTRATION.mean(),
                       ])

bar_data = np.array(bar_data)

fig = pl.figure(1)
fig.clf()
pl.bar(bar_x,bar_data[0],color = avg_color.preCA,label= 'Precursor PFCA')
pl.bar(bar_x,bar_data[1],bottom = bar_data[0],color = avg_color.shortCA,label= 'Short-Chain PFCA')
pl.bar(bar_x,bar_data[2],bottom = np.sum(bar_data[:2,:],axis=0),color = avg_color.longCA,label= 'Long-Chain PFCA')
pl.bar(bar_x,bar_data[3],bottom = np.sum(bar_data[:3,:],axis=0),color = avg_color.preSA,label= 'Precursor PFSA')
pl.bar(bar_x,bar_data[4],bottom = np.sum(bar_data[:4,:],axis=0),color = avg_color.shortSA,label= 'Short-Chain PFSA')
pl.bar(bar_x,bar_data[5],bottom = np.sum(bar_data[:5,:],axis=0),color = avg_color.longSA,label= 'Long-Chain PFSA')

pl.legend(reverse=True)



fig.savefig(save_folder+'/bar_soil.pdf',bbox_inches='tight')
