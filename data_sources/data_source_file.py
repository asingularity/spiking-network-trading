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

from data_source import data_source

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
	def get_future_values(self,data_row, start_steps_ahead=1, steps=1, step_size=1):
		if not self.UsedAlready:
			print '!!! *** CAUTION: You are cheating! *** !!!'
			self.UsedAlready=True

		if steps==1:
			return self.all_data[data_row, self.t + start_steps_ahead]
		else:
			return self.all_data[data_row, self.t + start_steps_ahead : self.t + start_steps_ahead + steps]

	def get_future_value(self, data_row, steps_ahead=0):
		return self.get_future_values(data_row, start_steps_ahead=steps_ahead)


			
			
			
			
			
			
			