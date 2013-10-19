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
	
	
class data_source_file(data_source):
	def __init__(self, data_file_list, skip_steps=0):
		
		self.all_data = None
		self.data_names = []
		self.t = 0
		self.UsedAlready = False
		
		index=0
		for data_file in data_file_list:
			
			fileName, fileExtension = os.path.splitext(data_file)
			if fileExtension == '' or fileExtension == '.mat':
				a=sio.loadmat(data_file+'.mat')			
				a=np.array(a['close'][skip_steps::]).flatten()
				#a=np.array(a[data_file][skip_steps::]).flatten()
				#print a.shape
				#print data_file
				#print a.shape[0]
			else:
				a = np.loadtxt(data_file)
			
			
			if self.all_data is None:
				self.all_data = np.zeros((len(data_file_list), a.shape[0]))
			
			self.all_data[index, :] = a[:]
			print self.all_data.shape
			self.data_names.append(data_file)
			
			index += 1
			
	def step(self):
		self.t+=1

	def get_current_time(self):
		return self.t
			
	def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
		# how many steps into the past?
		# returns array

		if order==-1:
			return self.all_data[data_row, self.t:self.t - step_size * steps:-step_size]
		else:
			return self.all_data[data_row, self.t - steps * step_size:self.t:step_size]

	def get_past_value(self,data_row,steps_back=0):
		return self.all_data[data_row, self.t - steps_back]

	def get_current_value(self,data_row):
		return self.all_data[data_row, self.t]

	# should not be used except for sanity checks:
	def get_future_values(self,data_row, start_steps_ahead=0, steps=1, step_size=1):
		if not self.UsedAlready:
			print '!!! *** CAUTION: You are cheating! *** !!!'
			self.UsedAlready=True

		if steps==1:
			return self.all_data[data_row, self.t + start_steps_ahead]
		else:
			pass

	def get_future_value(self, data_row, steps_ahead=0):
		return self.get_future_values(data_row, start_steps_ahead=steps_ahead)

	def plot_data(self, folder, data_row=0, start_time=0, end_time=-1, additional_data=None):		
		
		fig1 = plt.figure(figsize=(20, 10))
		ax1 = fig1.add_subplot(1,1,1)
		
		ax1.plot(self.all_data[data_row, start_time:end_time], 'b-')
		
		if additional_data is not None:
			ax1.plot(additional_data)
		
		#self.data_names[data_row]
		fig1.savefig(folder + '/' + 'DataSource' + '.png', dpi=100)
		
	def plot_all_data(self, folder, start_time=0, end_time=-1):
		for r in range(self.all_data.shape[0]):
			self.plot_data(folder, data_row=r, start_time=start_time, end_time=end_time)


class data_source_realtime_mysql(data_source):
	def __init__(self):
		pass

	def step(self):
		self.t+=1
		# TODO - has to wait until next time step

	def get_current_time(self):
		return self.t

	def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
		# how many steps into the past?
		# returns array
		pass

	def get_past_value(self,data_row,steps_back=0):
		pass

	def get_current_value(self,data_row):
		# [open,close,high,low]=mysql(['select open,close,high,low from tickdata where symbol = "' symbol '" order by data_date desc limit 1']);
		pass

	def plot_data(self, folder, data_row=0, start_time=0, end_time=-1):		

		fig1 = plt.figure(figsize=(14,8))
		ax1 = fig1.add_subplot(1,1,1)

		#ax1.plot(self.all_data[data_row, start_time:end_time], '-')
		fig1.savefig(folder + '/' + self.data_names[data_row] + '.png', dpi=100)


	
if __name__ == '__main__':
	
	
	# has inconsistent length of data:
	#data_source_1 = data_source_file(['ABT_21_days', 'BMY_21_days', 'ESRX_21_days', 'GILD_21_days', 'HCA_21_days', 'HLF_21_days', 'HOLX_21_days',
	#	'HUM_21_days', 'JNJ_21_days', 'KERX_21_days', 'MDT_21_days', 'MRK_21_days', 'PFE_21_days', 'STJ_21_days', 'TMO_21_days', 'UNH_21_days'])		
			
	# KERX and GILD have weird data:
	#data_source_1 = data_source_file(['ABT_21_days', 'ESRX_21_days', 'GILD_21_days', 'HLF_21_days', 'HOLX_21_days',
	#	'JNJ_21_days', 'KERX_21_days', 'MRK_21_days', 'PFE_21_days'])		
	
	# consistent data
	data_source_1 = data_source_file(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
		'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'])		
	
	#data_source_1.plot_all_data(folder='/Users/ibolyaszuromi/sp/plots/', start_time=0, end_time=-1)
	data_source_1.plot_all_data(folder='/Users/ibolyaszuromi/sp/plots/', start_time=23400*14, end_time=23400*15)
		
			
			
			
			
			
			
			
			
			
			