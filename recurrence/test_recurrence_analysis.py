import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.recurrence.real_time_recurrence_analyzer import real_time_recurrence_analyzer

from net.net_utils.set_results_folder import results_folder


def test_recurrence_analysis(filename):
	"""
	two algorithms:
		find state vectors within some distance, use resulting vector trajectories (future vectors) to predict a trajectory of state
		find state vectors within some distance, estimate average ratio for current point based on 
			statistics of ratios for these state vectors (future price / current price, given a prediction time)
			use this to make buy/sell decision in algorithm
	"""
	
	z_store = np.loadtxt(filename)
	z_store[np.nonzero(z_store < 0)] = 0
	
	#run_code_list(z_store)
	#run_k_means(z_store, k=3)
	
	
if __name__ == '__main__':
	
	
	filename = 'z_store.txt'
	test_recurrence_analysis(results_folder + '/' + filename)
	
	
	
	
	
	

	
	