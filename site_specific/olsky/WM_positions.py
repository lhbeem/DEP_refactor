# -*- coding: utf-8 -*-
"""
Created on Thu Oct  8 14:39:12 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'lookup'))

import paths
import argparse
import numpy as np



# calculate position of MW at Olksy landfill based on positions extracted from 
# Figure1-site plan =MEAD COORDINATE (EDK).dwg



benchmark = [16186300.12, 1246983] # in epsg:26919

# offset is realative to edge of the .dwg drawing in meters
# grid north is 15deg50'2" west of the paper edge
angle = 15+50/60 + 2/3600
offset = {'MW1S': [-77.2655, 537.2575],
          'MW2D': [-145.1096, 245.2197],
          'MW2S': [-139.7353, 246.1831],
          'MW3S': [30.5307, 308.0095],
          'MW4D': [149.464, 425.9142],
          'MW4S': [154.7506, 422.7399],
          'MW5S': [205.999, 156.6898],
          'MW6S': [59.4199, 59.4378],
          'MW7D': [-241.5911, 77.8999]}


