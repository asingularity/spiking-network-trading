# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
from scipy.signal import chirp

# ************ Data Sources ************

class data_source(object):
	def __init__(self):		
		pass
	
	def plot_data(self, folder, data_row=0, start_time=0, end_time=-1, additional_data=None, additional_v_lines=None, normalize_data=False, postfix=None):		
		
		if postfix is None:
			postfix = ''
		
		fig1 = plt.figure(figsize=(20, 10))
		ax1 = fig1.add_subplot(1,1,1)
		
		if normalize_data and additional_data is not None:
			print 'offset'
			print np.amin(additional_data)
			ax1.axhline(y=0, color='g')
			ax1.plot(2.0 * ( np.amax(additional_data) - np.amin(additional_data) ) * (self.all_data[data_row, start_time:end_time] - np.mean(self.all_data[data_row, start_time:end_time])), 'b-') #* (1.0 / np.amax(additional_data)), 'b-')
		else:
			ax1.plot(self.all_data[data_row, start_time:end_time], 'b-')

		if additional_data is not None:
			ax1.plot(additional_data, 'r-')

		if additional_v_lines is not None:
			for t in additional_v_lines:
				ax1.axvline(x=t, color='g')

		fig1.savefig(folder + '/' + 'DataSource' + postfix + '.png', dpi=100)

	def plot_all_data(self, folder, start_time=0, end_time=-1):
		for r in range(self.all_data.shape[0]):
			self.plot_data(folder, data_row=r, start_time=start_time, end_time=end_time)

