import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.net_utils.set_results_folder import results_folder
from net.recurrence.recurrence_analyzer import recurrence_analyzer

class real_time_recurrence_analyzer(recurrence_analyzer):
	def __init__(self, max_time=23400 * 50):
		'''
		something
		'''
		pass
	
	def step(self, state_vector, signal_data):
		'''
		gets a state vector, and one-dimensional signal data to predict, as an input
		store it in internal memory
		'''
		
		self._state_vector_history[self.t, :] = state_vector[:]
		self._signal_data[self.t] = signal_data
		
		self.t += 1
	
	def do_signal_change_prediction(history_steps=1000):
		pass
		
	
	