# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from data_sources import DataSourceFile
from interfaces import TradingInterfaceHistorical
from algorithms import CheatingAlg, SimpleAlg

if __name__ == '__main__':
	T=20*23400 #15*23400
	
	data_source_0 = DataSourceFile(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
		'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'], skip_steps=0*23400)
	
	trading_interface_0 = TradingInterfaceHistorical(data_source_0)
	
	alg_0 = CheatingAlg(data_source_0, trading_interface_0)
	
	for t in range(0,T):
		alg_0.step()

	alg_0.trading_interface.close()

	# ***** post-analysis *****

	ratios = alg_0.trading_interface.ratios
	ratio_times = alg_0.trading_interface.ratio_times
	print 'Mean Ratios: '+str(np.mean(ratios))
	print 'Prod Ratios: '+str(np.prod(ratios))
	
	results_folder = '/Users/ibolyaszuromi/sp/plots/'
	
	# if ResultsFolder does not exist, create it
	if not os.path.exists(results_folder):
		print 'Creating '+results_folder
		os.mkdir(results_folder)

	file_name = 'Test_'

	fig1 = plt.figure(figsize=(14, 8))

	ax1 = fig1.add_subplot(1, 1, 1) 
	ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
	ax1.axhline(y=1.0)
	
	fig1.savefig(results_folder + '/' + file_name + '.png', dpi=100)
	commands.getstatusoutput('open -a Preview ' + results_folder + '/' + file_name + '.png')
	
	
	