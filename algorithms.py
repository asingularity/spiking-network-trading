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
#from spiking_net import network


# ************ Algorithm Base Class ************

class Alg(object):
	def __init__(self, data_source, trading_interface, alg_params=None):
		self.data_source = data_source
		self.trading_interface = trading_interface
		self.alg_params = alg_params
		
	def step(self):
		self.data_source.step()

# ************ Simple Testing Algorithm ************

class CheatingAlg(Alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		
		self.data_index = data_index

		super(CheatingAlg, self).__init__(data_source, trading_interface)
		
	def step(self):
		
		if self.data_source.get_current_time() > 0:
			
			current_price = self.data_source.get_current_value(self.data_index)
			future_price = self.data_source.get_future_value(self.data_index, steps_ahead=127)
				
				
			if self.trading_interface.get_holding() and self.trading_interface.get_holding_time() > 127:
				self.trading_interface.close()
				
			if (not self.trading_interface.get_holding()) and future_price / current_price > 1.0 + 0.003:
				self.trading_interface.buy(self.data_index)
				
			if (not self.trading_interface.get_holding()) and future_price / current_price < 1.0 - 0.003:
				self.trading_interface.short_sell(self.data_index)
		
		super(CheatingAlg, self).step()


class CheatingFilteredAlg(Alg):
	def __init__(self, data_source, trading_interface):
		super(CheatingFilteredAlg, self).__init__(data_source, trading_interface)
		
	def step(self):
		super(CheatingFilteredAlg, self).step()
		

def Run():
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

	if False:
		
		ResultsFolder='/Users/intec/Work/Analyses2/'
		# if ResultsFolder does not exist, create it
		if not os.path.exists(ResultsFolder):
			print 'Creating '+ResultsFolder
			os.mkdir(ResultsFolder)
		FileName='Test_'

		print DataSource0.GetCurrentTime()

		fig1=plt.figure(figsize=(14,8))
		ax1=fig1.add_subplot(2,1,1) 

		P_t=Alg0.P_t[AlgParams['em_num_delays']*AlgParams['em_delay_length']:-AlgParams['predict_time']]
		prediction_array=Alg0.prediction_array[AlgParams['em_num_delays']*AlgParams['em_delay_length']:-AlgParams['predict_time']]

		#P_t[np.nonzero(P_t==0.0)]=np.nan #np.mean(P_t[np.nonzero(P_t!=0.0)])

		#prediction_array[np.nonzero(prediction_array==0.0)]=np.nan #np.mean(prediction_array[np.nonzero(prediction_array!=0.0)])
		#P_t[np.nonzero(P_t==0.0)]=np.nan

		start_i=5000
		end_i=T

		ax1.plot(P_t[start_i:end_i],'-')
		ax1.plot(prediction_array[start_i:end_i],'-')

		#ax1.plot(P_t[-10000:-1],'-')
		#ax1.plot(prediction_array[-10000:-1],'-')

		#ax1.plot(prediction_array+0.2,'-') #+0.2
		#ax1.set_ylim(-1.3,1.3)
		#ax1.plot(DataSource0.GetPastValues('filtered',AlgParams['T'],1,order=1))
		#ax1.axhline(y=0.0,color='r')

		ax1=fig1.add_subplot(2,1,2) 
		ax1.plot(RatioTimes,np.cumprod(Ratios),'r.-')
		ax1.axhline(y=1.0)
		fig1.savefig(ResultsFolder+'/'+FileName+'.png',dpi=100)
		commands.getstatusoutput('open -a Preview '+ResultsFolder+'/'+FileName+'.png')

# ************ Main ************
if __name__ == "__main__":
	Run()
