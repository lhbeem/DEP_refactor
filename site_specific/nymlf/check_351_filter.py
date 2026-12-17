# -*- coding: utf-8 -*-
"""
Created on Tue Sep 29 09:21:15 2026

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



lf = pd.read_excel(r"C:\Users\Lucas.Beem\OneDrive - State of Maine\Documents\data\common\NYMLF_.xlsx",'Data')
#%%
be = lf[lf.SAMPLE_ID == '351 W POWNAL RD-BE']
bt = lf[lf.SAMPLE_ID == '351 W POWNAL RD-BT']
be1 = lf[lf.SAMPLE_ID == '351 W POWNAL RD']