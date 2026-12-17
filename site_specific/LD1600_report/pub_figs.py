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



#%% median (p50) and textual max ground water


xtick = ['Tier I', 'Tier II', 'Tier III', 'Tier IV', 'Tier NA']
for clr,clr2 in zip ( [hot_colors.lightgreen,hot_colors.lightblue] , ['green','blue'] ) :
    bars = []
    for data in [T1,T2,T3,T4,TA]:
        bars.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    
    
    fig = pl.figure(1,figsize=[8,5])
    fig.clf()
    ax = fig.add_subplot(111)
    
    
    
    ax.bar(xtick,bars,color=clr)
    ax.set_ylabel( 'Concentration (ppt)')
    
    fig.savefig(save_folder+'/tier_gw_median_{}.png'.format(clr2),bbox_inches='tight',dpi=300)
    
    for i,(bar,data) in enumerate(zip( bars,[T1,T2,T3,T4,TA] )):
        ax.text(i,18, 'maximum\n= {}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')
    
    ax.set_ylim([0,18])
    fig.savefig(save_folder+'/tier_gw_median_{}_max.png'.format(clr2),bbox_inches='tight',dpi=300)
    
#%% median (p50) and textual max ground water
xtick = ['Tier I', 'Tier II', 'Tier III', 'Tier IV', 'Tier NA']
for clr,clr2 in zip ( [hot_colors.lightgreen,hot_colors.lightblue] , ['green','blue'] ) :
    bars = []
    for data in [T1_sl,T2_sl,T3_sl,T4_sl,TA_sl]:
        bars.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    
    
    fig = pl.figure(1,figsize=[8,5])
    fig.clf()
    ax = fig.add_subplot(111)
    
    
    
    ax.bar(xtick,bars,color=clr)
    ax.set_ylabel( 'Concentration (ppt)')
    
    fig.savefig(save_folder+'/tier_sl_median_{}.png'.format(clr2),bbox_inches='tight',dpi=300)
    
    for i,(bar,data) in enumerate(zip( bars,[T1_sl,T2_sl,T3_sl,T4_sl,TA_sl] )):
        ax.text(i,23*.99, '{}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')
    
    ax.set_ylim([0,23])
    fig.savefig(save_folder+'/tier_sl_median_{}_max.png'.format(clr2),bbox_inches='tight',dpi=300)

    
#%% TIERS median concentrations for gw and soil on one figure with maximum concentration text

n_T1 = len(set(T1.SAMPLE_POINT_SEQ))
n_T2 = len(set(T2.SAMPLE_POINT_SEQ))
n_T3 = len(set(T3.SAMPLE_POINT_SEQ))
n_T4 = len(set(T4.SAMPLE_POINT_SEQ))
n_TA = len(set(TA.SAMPLE_POINT_SEQ))
       

n_T1s = len(set(T1_sl.SAMPLE_POINT_SEQ))
n_T2s = len(set(T2_sl.SAMPLE_POINT_SEQ))
n_T3s = len(set(T3_sl.SAMPLE_POINT_SEQ))
n_T4s = len(set(T4_sl.SAMPLE_POINT_SEQ))
n_TAs = len(set(TA_sl.SAMPLE_POINT_SEQ))

                              
xtick1 = ['Tier I\nn={:,}'.format(n_T1), 'Tier II\nn={:,}'.format(n_T2),
         'Tier III\nn={:,}'.format(n_T3), 'Tier IV\nn={:,}'.format(n_T4),
         'Tier NA\nn={:,}'.format(n_TA),]
xtick2 = ['Tier I\nn={:,}'.format(n_T1s), 'Tier II\nn={:,}'.format(n_T2s),
         'Tier III\nn={:,}'.format(n_T3s), 'Tier IV\nn={:,}'.format(n_T4s),
         'Tier NA\nn={:,}'.format(n_TAs),]


bars_gw = []
for data in [T1,T2,T3,T4,TA]:
    bars_gw.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    

fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(121)
ax.bar(xtick1,bars_gw,color=hot_colors.lightblue)
ax.set_ylabel('Median Total PFAS Groundwater Concentration (ng/L;ppt)')
for i,(bar,data) in enumerate(zip( bars_gw,[T1,T2,T3,T4,TA] )):
    ax.text(i,18*.99,'{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')

ax.set_ylim([0,18])

bars_sl = []
for data in [T1_sl,T2_sl,T3_sl,T4_sl,TA_sl]:
    bars_sl.append(data[data.CONCENTRATION > 0].CONCENTRATION.median())    


ax = fig.add_subplot(122)
ax.bar(xtick2,bars_sl,color=hot_colors.lightgreen)
ax.set_ylabel('Median Total PFAS Soil Concentration (ng/g;ppb)')

for i,(bar,data) in enumerate(zip( bars_sl,[T1_sl,T2_sl,T3_sl,T4_sl,TA_sl] )):
    ax.text(i,23*.99, '{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')

ax.set_ylim([0,23])

fig.savefig(save_folder+'/tier_median_gw_sl.png',bbox_inches='tight',dpi=300)


## teirs as individual soil and gw figures 


fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)
ax.bar(xtick1,bars_gw,color=hot_colors.lightblue)
ax.set_ylabel('Median Total PFAS Groundwater Concentration (ng/L;ppt)')
for i,(bar,data) in enumerate(zip( bars_gw,[T1,T2,T3,T4,TA] )):
    ax.text(i,18*.99,'{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')

ax.set_ylim([0,18])
fig.savefig(save_folder+'/tier_median_gw.png',bbox_inches='tight',dpi=300)


fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)
ax.bar(xtick2,bars_sl,color=hot_colors.lightgreen)
ax.set_ylabel('Median Total PFAS Soil Concentration (ng/g;ppb)')

for i,(bar,data) in enumerate(zip( bars_sl,[T1_sl,T2_sl,T3_sl,T4_sl,TA_sl] )):
    ax.text(i,23*.99, '{:,}'.format(round(data.CONCENTRATION.max())),ha='center',va='top')

ax.set_ylim([0,23])

fig.savefig(save_folder+'/tier_median_sl.png',bbox_inches='tight',dpi=300)




#%% soil cdf by tier
fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)


bins = np.logspace(-1, np.ceil(np.log10(T1_sl.CONCENTRATION.max())),num=50)
count1, edge1 = np.histogram(T1_sl[T1_sl.CONCENTRATION > 0].CONCENTRATION,bins=bins)
count2, edge2 = np.histogram(T2_sl[T2_sl.CONCENTRATION > 0].CONCENTRATION,bins=bins)
count3, edge3 = np.histogram(T3_sl[T3_sl.CONCENTRATION > 0].CONCENTRATION,bins=bins)
count4, edge4 = np.histogram(T4_sl[T4_sl.CONCENTRATION > 0].CONCENTRATION,bins=bins)
countA, edgeA = np.histogram(TA_sl[TA_sl.CONCENTRATION > 0].CONCENTRATION,bins=bins)


ax.plot(edge1[1:],count1,label='Tier I')
ax.plot(edge2[1:],count2,label='Tier II')
ax.plot(edge3[1:],count3,label='Tier III')
ax.plot(edge4[1:],count4,label='Tier IV')
ax.plot(edgeA[1:],countA,label='Tier NA')   

ax.set_xscale('log')
ax.legend()
ax.set_xlabel('Soil Concentration (ppt)')
ax.set_ylabel('Count')

fig.savefig(save_folder+'/tier_pdf_sl.png',bbox_inches='tight',dpi=300)

#%% site type : on one figure median gw and sl
gw_bar = representative_concentration(gw[gw.PARAMETER == 'TOTAL_PFAS'])
sl_bar = representative_concentration(sl[sl.PARAMETER == 'TOTAL_PFAS'])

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
    n_gw.append(len(set(gw_type.SAMPLE_POINT_SEQ)))
    
    
    sl_type = sl_bar[sl_bar.SITE_TYPE.isin(types)]
    bars_sl.append(sl_type[sl_type.CONCENTRATION > 0].CONCENTRATION.median())    
    maxs_sl.append(sl_type[sl_type.CONCENTRATION > 0].CONCENTRATION.max()) 
    n_sl.append(len(set(sl_type.SAMPLE_POINT_SEQ)))

xtick1 = ['Sludge\nn={:,}'.format(n_gw[0]),'Septage\nn={}'.format(n_gw[1]),'Landfill\nn={}'.format(n_gw[2])]
xtick2 = ['Sludge\nn={:,}'.format(n_sl[0]),'Septage\nn={}'.format(n_sl[1]),'Landfill\nn={}'.format(n_sl[2])]







fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(121)
ax.bar(xtick1,bars_gw,color=hot_colors.lightblue)
ax.set_ylabel('Median Total PFAS Groundwater Concentration (ng/L;ppt)')
for i,mx in enumerate(maxs_gw):
    ax.text(i,8*.98,'{:,}'.format(round(mx)),ha='center',va='top')
ax.set_ylim([0,8])


ax = fig.add_subplot(122)
ax.bar(xtick2,bars_sl,color=hot_colors.lightgreen)
ax.set_ylabel('Median Total PFAS Soil Concentration (ng/g;ppb)')

for i,mx in enumerate( maxs_sl):
    ax.text(i,26*.98, '{:,}'.format(round(mx)),ha='center',va='top')

ax.set_ylim([0,26])

fig.savefig(save_folder+'/type_median_gw_sl.png',bbox_inches='tight',dpi=300)



#%% soil pdf by site type

fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(111)

counts = []
edge = []
bins = np.logspace(-1, np.ceil(np.log10(sl_bar.CONCENTRATION.max())),num=20)
for types in [['SLUDGE','CLASS A'], ['SEPTAGE'], ['LANDFILL']]:
    sl_type = sl_bar[sl_bar.SITE_TYPE.isin(types)]
    c, e = np.histogram(sl_type[sl_type.CONCENTRATION > 0].CONCENTRATION,bins=bins)
    counts.append(c)
    edge.append(e)
    

ax.plot(edge[0][1:],counts[0],label='sludge')
ax.plot(edge[1][1:],counts[1],label='septage')
ax.plot(edge[2][1:],counts[2],label='landfill')

ax.set_xscale('log')
ax.legend()
ax.set_xlabel('Concentration (ppb)')
ax.set_ylabel('Count per Concentration Bin')


fig.savefig(save_folder+'/type_soil_pdf.png',dpi=300)

fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(111)
ax.plot(edge[0][1:],counts[0] / counts[0].max(),label='sludge')
ax.plot(edge[1][1:],counts[1]/ counts[1].max(),label='septage')
ax.plot(edge[2][1:],counts[2]/ counts[2].max(),label='landfill')
ax.set_xscale('log')
ax.legend()
ax.set_xlabel('Concentration (ppb)')
ax.set_ylabel('Normalized Fraction per Concentration Bin')

fig.savefig(save_folder+'/type_soil_pdf_norm.png',dpi=300)

fig = pl.figure(1,figsize=[8,6])
fig.clf()
ax = fig.add_subplot(111)
ax.plot(edge[0][1:],np.cumsum(counts[0]) / np.cumsum(counts[0]).max(),label='sludge')
ax.plot(edge[1][1:],np.cumsum(counts[1])/ np.cumsum(counts[1]).max(),label='septage')
ax.plot(edge[2][1:],np.cumsum(counts[2])/ np.cumsum(counts[2]).max(),label='landfill')
ax.set_xscale('log')
ax.legend()
ax.set_xlabel('Concentration (ppb)')
ax.set_ylabel('Cumulative Fraction')
fig.savefig(save_folder+'/type_soil_cdf.png',dpi=300)

#%% soil by year 
total_soil = representative_concentration(sl[(~sl.FIRST_YEAR_SPREAD.isna()) & (sl.PARAMETER=='TOTAL_PFAS')])

#%%
fig = pl.figure(1,figsize=[8,8])
fig.clf()
ax = fig.add_subplot(311)
pl.plot(total_soil.FIRST_YEAR_SPREAD , total_soil.CONCENTRATION,'.')
ax.text(1975,2500,'First Year Spread')
ax.set_ylabel('Concentration (ppt)')
ax = fig.add_subplot(312)
pl.plot(total_soil.LAST_YEAR_SPREAD , total_soil.CONCENTRATION,'.')
ax.text(1975,2500,'Last Year Spread')
ax.set_ylabel('Concentration (ppt)')

ax = fig.add_subplot(313)
pl.plot(total_soil.YEARS_SPREAD , total_soil.CONCENTRATION,'.')
ax.text(0,2500,'Spread Duration (yr)')
ax.set_ylabel('Concentration (ppt)')



fig.savefig(save_folder+'/soil_by_year.png',bbox_inches='tight',dpi=300)

#%% cdf filled polygons by tiers
gw_total = representative_concentration(gw[gw.PARAMETER=='TOTAL_PFAS'])
#%%

bins = np.logspace(-1, np.ceil(np.log10(gw_total.CONCENTRATION.max())),num=50)

count, edge = np.histogram(gw_total.CONCENTRATION,bins=bins)
count1, edge1 = np.histogram(T1.CONCENTRATION,bins=bins)
count2, edge2 = np.histogram(T2.CONCENTRATION,bins=bins)
count3, edge3 = np.histogram(T3.CONCENTRATION,bins=bins)
count4, edge4 = np.histogram(T4.CONCENTRATION,bins=bins)
countA, edgeA = np.histogram(TA.CONCENTRATION,bins=bins)


fig = pl.figure(1,figsize=[8,8])
fig.clf()
ax = fig.add_subplot(111)

# ax.plot(edge[1:],count)
ax.set_xscale('log')
ax.fill_between(bins[1:], count1,label='Tier I')
ax.fill_between(bins[1:], count2+count1, y2 = count1,label='Tier II')
ax.fill_between(bins[1:], count3+count2+count1, y2 = count1+count2,label='Tier III')
ax.fill_between(bins[1:], count4+count3+count2+count1, y2 = count1+count2+count3,label='Tier IV')
ax.fill_between(bins[1:], countA+count4+count3+count2+count1, y2 = count1+count2+count3+count4,label='Tier NA')

ax.legend()
ax.set_xlabel('Concentration (ppt)')
ax.set_ylabel('Count')
fig.savefig(save_folder+'/stacked_cdf_tier_gw.png',bbox_inches='tight',dpi=300)


counts = []
counts.append(count1)
counts.append(count2)
counts.append(count3)
counts.append(count4)
counts.append(countA)
counts = np.array(counts)

counts_norm = counts / np.sum(counts,axis=0)
fig = pl.figure(1,figsize=[8,8])
fig.clf()
ax = fig.add_subplot(111)

for i in range(len(counts_norm)):
    if i == 0:
        top = counts_norm[0,:]
        bottom = 0
    else:
        top =  np.sum(counts_norm[:i+1,:],axis=0)
        bottom =  np.sum(counts_norm[:i,:],axis=0)
        
    ax.fill_between(bins[1:], top, y2 = bottom)

ax.set_xscale('log')
# ax.legend()
ax.set_xlabel('Concentration (ppt)')
ax.set_ylabel('Fraction')

fig.savefig(save_folder+'/stacked_cdf_gw_norm.png',bbox_inches='tight',dpi=300)





#%% stacked by generator 
top_gens = ['Kennebec Sanitary TD','SD Warren','LAWPCA', 'Kimberly Clark',
            'Portland Water District','Freeport SD','Brewer WWTP',
            'Great Northern Paper (Sludge)','Kennebunk SD','Brunswick SD',]

gw_gen = gw[gw.LICENSEE.isin(top_gens)]

gw_gen_total = representative_concentration(gw_gen[gw_gen.PARAMETER=='TOTAL_PFAS'])

#%%
bins = np.logspace(-1, np.ceil(np.log10(gw_gen_total.CONCENTRATION.max())),num=50)
counts = []
for gen in top_gens:
    count, _ = np.histogram(gw_gen_total[gw_gen_total.LICENSEE == gen].CONCENTRATION,bins=bins)
    counts.append(count)

counts = np.array(counts)
fig = pl.figure(1,figsize=[8,8])
fig.clf()
ax = fig.add_subplot(111)

for i in range(len(counts)):
    if i == 0:
        top = counts[0,:]
        bottom = 0
    else:
        top =  np.sum(counts[:i+1,:],axis=0)
        bottom =  np.sum(counts[:i,:],axis=0)
        
    ax.fill_between(bins[1:], top, y2 = bottom ,label=top_gens[i])

ax.set_xscale('log')
ax.legend()
ax.set_xlabel('Concentration (ppt)')
ax.set_ylabel('Count')

fig.savefig(save_folder+'/stacked_cdf_gen_gw.png',bbox_inches='tight',dpi=300)


#%%
counts_norm = counts / np.sum(counts,axis=0)
fig = pl.figure(1,figsize=[8,8])
fig.clf()
ax = fig.add_subplot(111)

for i in range(len(counts_norm)):
    if i == 0:
        top = counts_norm[0,:]
        bottom = 0
    else:
        top =  np.sum(counts_norm[:i+1,:],axis=0)
        bottom =  np.sum(counts_norm[:i,:],axis=0)
        
    ax.fill_between(bins[1:], top, y2 = bottom ,label=top_gens[i])

ax.set_xscale('log')
# ax.legend()
ax.set_xlabel('Concentration (ppt)')
ax.set_ylabel('Fraction')

fig.savefig(save_folder+'/stacked_cdf_gen_gw_norm.png',bbox_inches='tight',dpi=300)


#%% 



#%% tiers pdf
bins = np.logspace(-1, np.ceil(np.log10(T1.CONCENTRATION.max())),num=15)
count1, edge1 = np.histogram(T1.CONCENTRATION,bins=bins)

bins = np.logspace(-1, np.ceil(np.log10(T2.CONCENTRATION.max())),num=15)
count2, edge2 = np.histogram(T2.CONCENTRATION,bins=bins)

bins = np.logspace(-1, np.ceil(np.log10(T3.CONCENTRATION.max())),num=15)
count3, edge3 = np.histogram(T3.CONCENTRATION,bins=bins)

bins = np.logspace(-1, np.ceil(np.log10(T4.CONCENTRATION.max())),num=8)
count4, edge4 = np.histogram(T4.CONCENTRATION,bins=bins)

bins = np.logspace(-1, np.ceil(np.log10(TA.CONCENTRATION.max())),num=15)
countA, edgeA = np.histogram(TA.CONCENTRATION,bins=bins)

fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(211)

ax.set_xscale('log')
ax.plot(edge1[1:],count1 / max(count1),label = 'T1')
ax.plot(edge2[1:],count2/ max(count2),label = 'T2')
ax.plot(edge3[1:],count3/ max(count3),label = 'T3')
ax.plot(edge4[1:],count4/ max(count4),label = 'T4') 
ax.plot(edgeA[1:],countA/ max(countA),label = 'NA') 

ax.legend()
ax.set_ylabel('Normalized Fraction')

ax = fig.add_subplot(212)

ax.set_xscale('log')
ax.plot(edge1[1:],count1 ,label = 'T1')
ax.plot(edge2[1:],count2,label = 'T2')
ax.plot(edge3[1:],count3,label = 'T3')
ax.plot(edge4[1:],count4,label = 'T4') 
ax.plot(edgeA[1:],countA,label = 'NA') 

ax.legend()
ax.set_xlabel('Concentration (ppt)')
ax.set_ylabel('Count')

fig.savefig(save_folder +'/tier_pdf.png',bbox_inches='tight',dpi=300)


#%%
T1_m = T1.CONCENTRATION.mean()
T2_m = T2.CONCENTRATION.mean()
T3_m = T3.CONCENTRATION.mean()
T4_m = T4.CONCENTRATION.mean()
TA_m = TA.CONCENTRATION.mean()

T1_nd = len(T1[T1.CONCENTRATION == 0 ]) / len(T1) * 1000
T2_nd = len(T2[T2.CONCENTRATION == 0 ]) / len(T1) * 1000
T3_nd = len(T3[T3.CONCENTRATION == 0 ]) / len(T1) * 1000
T4_nd = len(T4[T4.CONCENTRATION == 0 ]) / len(T1) * 1000
TA_nd = len(TA[TA.CONCENTRATION == 0 ]) / len(T1) * 1000

t10 = T1[T1.CONCENTRATION > 0].CONCENTRATION
t20 = T2[T2.CONCENTRATION > 0].CONCENTRATION
t30 = T3[T3.CONCENTRATION > 0].CONCENTRATION
t40 = T4[T4.CONCENTRATION > 0].CONCENTRATION
tA0 = TA[TA.CONCENTRATION > 0].CONCENTRATION

T1_m2 = t10.median()
T2_m2 = t20.median()
T3_m2 = t30.median()
T4_m2 = t40.median()
TA_m2 = tA0.median()

T1_75 = np.percentile(t10,75)
T2_75 = np.percentile(t20,75)
T3_75 = np.percentile(t30,75)
T4_75 = np.percentile(t40,75)
TA_75 = np.percentile(tA0,75)


fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)

# ax.bar(1,T1_m, width = .1,color='tab:blue',label='avg all')
# ax.bar(2,T2_m, width = .1,color='tab:blue')
# ax.bar(3,T3_m, width = .1,color='tab:blue')
# ax.bar(4,T4_m, width = .1,color='tab:blue')
# ax.bar(5,TA_m, width = .1,color='tab:blue')


# ax.bar(1.1,T1_nd, width = .1,color='tab:orange',label='per mil ND')
# ax.bar(2.1,T2_nd, width = .1,color='tab:orange')
# ax.bar(3.1,T3_nd, width = .1,color='tab:orange')
# ax.bar(4.1,T4_nd, width = .1,color='tab:orange')
# ax.bar(5.1,TA_nd, width = .1,color='tab:orange')

ax.bar(1.2,T1_m2, width = .1,color='tab:green',label='p50 * 10')
ax.bar(2.2,T2_m2, width = .1,color='tab:green')
ax.bar(3.2,T3_m2, width = .1,color='tab:green')
ax.bar(4.2,T4_m2, width = .1,color='tab:green')
ax.bar(5.2,TA_m2, width = .1,color='tab:green')

# ax.bar(1.3,T1_75*10, width = .1,color='tab:red',label='p75 * 10')
# ax.bar(2.3,T2_75*10, width = .1,color='tab:red')
# ax.bar(3.3,T3_75*10, width = .1,color='tab:red')
# ax.bar(4.3,T4_75*10, width = .1,color='tab:red')
# ax.bar(5.3,TA_75*10, width = .1,color='tab:red')

# ax.bar(1.4,t10.mean(), width = .1,color='k',label='avg >0')
# ax.bar(2.4,t20.mean(), width = .1,color='k')
# ax.bar(3.4,t30.mean(), width = .1,color='k')
# ax.bar(4.4,t40.mean(), width = .1,color='k')
# ax.bar(5.4,tA0.mean(), width = .1,color='k')


ax.legend()
ax.set_xlabel('Tier')
ax.set_ylabel('Concentration(ppt)\nPer mil (for ND)')

fig.savefig(save_folder +'/compare_metric.png',bbox_inches='tight',dpi=300)



#%%
# if site teir is I II III IV or NA (there are no site types other than sludge)


colors = ['tab:blue','tab:orange','tab:green','tab:red','tab']

fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)

for i,data in enumerate([T1,T2,T3,T4,TA]):
    sludge = data[data.SITE_TYPE.isin(['SLUDGE','CLASS A'])]
    landfill = data[data.SITE_TYPE == 'LANDFILL']
    septage = data[data.SITE_TYPE == 'SEPTAGE']
    
    if len(sludge) > 0:
        ax.bar(i-.1,np.percentile(sludge.CONCENTRATION,75),width = .1, color='tab:blue')
    if len(landfill) > 0:
        ax.bar(i,np.percentile(landfill.CONCENTRATION,75),width = .1, color='tab:orange')
    if len(septage) > 0: 
        ax.bar(i+.1,np.percentile(septage.CONCENTRATION,75),width = .1, color='tab:red')

#%% site type all

labels = ['sludge','landfill','spetage']
fig = pl.figure(1,figsize=[8,5])
fig.clf()
ax = fig.add_subplot(111)

for i,types in enumerate( [['SLUDGE','CLASS A'],['LANDFILL'],['SEPTAGE']] ):
    data = gw_total[(gw_total.SITE_TYPE.isin(types)) & (gw_total.LICENSEE != 'Kennebec Sanitary TD')]
    
    print(data[data.CONCENTRATION > 2000].LICENSEE)
    
    bins = np.logspace(-1, (np.log10(data.CONCENTRATION.max())),num=15)
    count1, edge1 = np.histogram(data.CONCENTRATION,bins=bins)

    ax.plot(edge1[1:],count1/ count1.max(),label=labels[i])
    
ax.set_xscale('log')
ax.legend()
#%% stacked bar graphs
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
#%%
fig = pl.figure(1,figsize=(8,5))
fig.clf()
pl.bar(bar_x,bar_data[0],color = avg_color.preCA,label= 'Precursor PFCA')
pl.bar(bar_x,bar_data[1],bottom = bar_data[0],color = avg_color.shortCA,label= 'Short-Chain PFCA')
pl.bar(bar_x,bar_data[2],bottom = np.sum(bar_data[:2,:],axis=0),color = avg_color.longCA,label= 'Long-Chain PFCA')
pl.bar(bar_x,bar_data[3],bottom = np.sum(bar_data[:3,:],axis=0),color = avg_color.preSA,label= 'Precursor PFSA')
pl.bar(bar_x,bar_data[4],bottom = np.sum(bar_data[:4,:],axis=0),color = avg_color.shortSA,label= 'Short-Chain PFSA')
pl.bar(bar_x,bar_data[5],bottom = np.sum(bar_data[:5,:],axis=0),color = avg_color.longSA,label= 'Long-Chain PFSA')

pl.legend(reverse=True)

pl.ylabel('Concentration (ppt)')

fig.savefig(save_folder+'/bar_type_gw.png',bbox_inches='tight',dpi=300)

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

fig = pl.figure(1,figsize=(8,5))
fig.clf()
pl.bar(bar_x,bar_data[0],color = avg_color.preCA,label= 'Precursor PFCA')
pl.bar(bar_x,bar_data[1],bottom = bar_data[0],color = avg_color.shortCA,label= 'Short-Chain PFCA')
pl.bar(bar_x,bar_data[2],bottom = np.sum(bar_data[:2,:],axis=0),color = avg_color.longCA,label= 'Long-Chain PFCA')
pl.bar(bar_x,bar_data[3],bottom = np.sum(bar_data[:3,:],axis=0),color = avg_color.preSA,label= 'Precursor PFSA')
pl.bar(bar_x,bar_data[4],bottom = np.sum(bar_data[:4,:],axis=0),color = avg_color.shortSA,label= 'Short-Chain PFSA')
pl.bar(bar_x,bar_data[5],bottom = np.sum(bar_data[:5,:],axis=0),color = avg_color.longSA,label= 'Long-Chain PFSA')

pl.legend(reverse=True)

pl.ylabel('Concentration (ppt)')

fig.savefig(save_folder+'/bar_type_soil.png',bbox_inches='tight')

#%% stacked bar graph by teirs


T1 = representative_concentration(gw[gw.SITE_TIER == 'TIER I'], params_pfas_class)
T2 = representative_concentration(gw[gw.SITE_TIER == 'TIER II'], params_pfas_class)
T3 = representative_concentration(gw[gw.SITE_TIER == 'TIER III'], params_pfas_class)
T4 = representative_concentration(gw[gw.SITE_TIER == 'TIER IV'], params_pfas_class)
TA = representative_concentration(gw[gw.SITE_TIER.isin(['CLASS A', 'TIER NA'])], params_pfas_class)

n_T1 = len(set(T1.SAMPLE_POINT_SEQ))
n_T2 = len(set(T2.SAMPLE_POINT_SEQ))
n_T3 = len(set(T3.SAMPLE_POINT_SEQ))
n_T4 = len(set(T4.SAMPLE_POINT_SEQ))
n_TA = len(set(TA.SAMPLE_POINT_SEQ))
                                     
bar_x = ['Tier I\nn = {}'.format(n_T1), 'Tier II\nn = {}'.format(n_T2),
         'Tier III\nn = {}'.format(n_T3), 'Tier IV\nn = {}'.format(n_T4),
         'Tier NA\nn = {}'.format(n_TA),]

bar_data = []

for param in params_pfas_class:
    bar_data.append( [ T1[T1.PARAMETER == param].CONCENTRATION.mean(),
                       T2[T2.PARAMETER == param].CONCENTRATION.mean(),
                       T3[T3.PARAMETER == param].CONCENTRATION.mean(),
                       T4[T4.PARAMETER == param].CONCENTRATION.mean(),
                       TA[TA.PARAMETER == param].CONCENTRATION.mean(),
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



fig.savefig(save_folder+'/bar_teir_gw.png',bbox_inches='tight',dpi=300)

#%% concentration by teir soil stacked bar
T1 = representative_concentration(sl[sl.SITE_TIER == 'TIER I'], params_pfas_class)
T2 = representative_concentration(sl[sl.SITE_TIER == 'TIER II'], params_pfas_class)
T3 = representative_concentration(sl[sl.SITE_TIER == 'TIER III'], params_pfas_class)
T4 = representative_concentration(sl[sl.SITE_TIER == 'TIER IV'], params_pfas_class)
TA = representative_concentration(sl[sl.SITE_TIER.isin(['CLASS A', 'TIER NA'])], params_pfas_class)

n_T1 = len(set(T1.SAMPLE_POINT_SEQ))
n_T2 = len(set(T2.SAMPLE_POINT_SEQ))
n_T3 = len(set(T3.SAMPLE_POINT_SEQ))
n_T4 = len(set(T4.SAMPLE_POINT_SEQ))
n_TA = len(set(TA.SAMPLE_POINT_SEQ))
                                     
bar_x = ['Tier I\nn = {}'.format(n_T1), 'Tier II\nn = {}'.format(n_T2),
         'Tier III\nn = {}'.format(n_T3), 'Tier IV\nn = {}'.format(n_T4),
         'Tier NA\nn = {}'.format(n_TA),]

bar_data = []

for param in params_pfas_class:
    bar_data.append( [ T1[T1.PARAMETER == param].CONCENTRATION.mean(),
                       T2[T2.PARAMETER == param].CONCENTRATION.mean(),
                       T3[T3.PARAMETER == param].CONCENTRATION.mean(),
                       T4[T4.PARAMETER == param].CONCENTRATION.mean(),
                       TA[TA.PARAMETER == param].CONCENTRATION.mean(),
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



fig.savefig(save_folder+'/bar_tier_sl.png',bbox_inches='tight',dpi=300)


#%% groundwater scatter v distance 
scatter = [pie_data.NEAR_DIST_FT.to_list(),pie_data.CONCENTRATION.to_list()]
scatter = np.array(scatter).T

I = scatter[:,1] >= 20

fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.plot(scatter[I,0],scatter[I,1],'.',color=avg_color.longSA,label='Sum of 6 PFAS > 20 ppt')
ax.set_xlim([0,5000])
ax.set_xlabel('Distance (feet)')
ax.set_ylabel('Sum of 6 Concentration (ppt)')

ax.legend()
fig.savefig(save_folder+'/dist.png',bbox_inches='tight',dpi=300)


#%% cdf distance 
bins = np.arange(0,5000,100)
I = scatter[:,1] == 0 
I2 = (scatter[:,1] < 20) & (scatter[:,1] > 0)
I3 = scatter[:,1] >= 20
count, edge = np.histogram(scatter[I,0],bins=bins)
cuml = np.cumsum(count)/ sum(I)
count2, edge2 = np.histogram(scatter[I2,0],bins=bins)
cuml2 = np.cumsum(count2)/ sum(I2)
count3, edge3 = np.histogram(scatter[I3,0],bins=bins)
cuml3 = np.cumsum(count3)/ sum(I3)
count4, edge4 = np.histogram(scatter[:,0],bins=bins)
cuml4 = np.cumsum(count4)/ len(scatter[:,0])


fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.plot(edge[1:],count / max(count),label = 'SUM of 6 PFAS == 0')
ax.plot(edge2[1:],count2/ max(count2),label = 'SUM of 6 PFAS < 20 and >0')
ax.plot(edge3[1:],count3/ max(count3),label = 'SUM of 6 PFAS > 20')
ax.plot(edge4[1:],count4/ max(count4),label = 'All Samples')   

x.plot(edge[1:],count ,label = 'SUM of 6 PFAS == 0')
ax.plot(edge2[1:],count2,label = 'SUM of 6 PFAS < 20 and >0')
ax.plot(edge3[1:],count3,label = 'SUM of 6 PFAS > 20')
ax.plot(edge4[1:],count4,label = 'All Samples')  



ax.legend(loc='right')
ax.set_prop_cycle(None)
ax.plot(edge[1:],cuml)
ax.plot(edge2[1:],cuml2)
ax.plot(edge3[1:],cuml3)
ax.plot(edge4[1:],cuml4)
ax.set_xlabel('Distance (feet)')
ax.set_ylabel('Normalized Count / Cumulative Fraction')

fig.savefig(save_folder+'/dist_c.pdf',bbox_inches='tight')




#%% septage scatte v dist
pie_data_sub = pie_data[pie_data.SITE_TYPE == 'SEPTAGE']
pie_data_sub = pie_data_sub[pie_data_sub.NEAR_DIST_FT <5000]
scatter = [pie_data_sub.NEAR_DIST_FT.to_list(),pie_data_sub.CONCENTRATION.to_list()]
scatter = np.array(scatter).T

I = scatter[:,1] >= 20

fig = pl.figure(1)
fig.clf()
ax = fig.add_subplot(111)
ax.plot(scatter[I,0],scatter[I,1],'.',color=avg_color.longSA,label='Sum of 6 PFAS > 20 ppt')
ax.set_xlim([0,5000])
ax.set_xlabel('Distance (feet)')
ax.set_ylabel('Sum of 6 Concentration (ppt)')

# ax.legend()
fig.savefig(save_folder+'/dist_septage.png',bbox_inches='tight',dpi=300)


#%% how many site are above threshold for lonf chain PFCA