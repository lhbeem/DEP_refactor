# -*- coding: utf-8 -*-
"""
Created on Wed Sep 30 08:33:57 2026

@author: Lucas.Beem
"""

import os
import sys
base_folder = os.path.dirname(__file__) #folder that contains the script
sys.path.append(os.path.join(base_folder,'lookup'))

import paths
import argparse
import numpy as np



#UTM19N NAD83 epsg:26919
Wood_waste = {'WW13': [16186626.86,1246855.67],
              'WW14': [16186602.66,1246970.73],
              'WW15': [16186747.26,1246961.88],
              'WW16': [16186791.18,1246894.58]}

basin_71   = {'LMS28': [16186491.93,1247169.39],
              'LMS29': [16186530.11,1247051.49],
              'LMS30': [16186407.72,1247001.30],
              'LMS31': [16186337.70,1247148.81]}

basin_72   = {'LMN18': [16186756.35,1247060.13],
              'LMN19': [16186743.87,1247163.64],
              'LMN20': [16186644.97,1247187.09],
              'LMN21': [16186649.84,1247066.79],
              'LMN52': [16186764.78,1247125.38]}


def main(args):
    return
    



if __name__=="__main__":
    parser= argparse.ArgumentParser()

    parser.add_argument('-a','--aa' , action ='store_false',help='help')

    args = parser.parse_args()
    main(args)