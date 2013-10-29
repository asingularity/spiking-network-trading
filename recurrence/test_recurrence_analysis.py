import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.net_utils.set_results_folder import results_folder

def run_code_list(z_store):
	z_store[np.nonzero(z_store < 0)] = 0
	
	code_list = np.zeros(z_store.shape[0])
	for row in range(z_store.shape[0]):
		v = BitArray(z_store[row, :])
		code_list[row] = v.uint
						
	print len(code_list)
	u = np.unique(code_list)
	print len(u)
					
def run_k_means(z_store, k=3):
	[centroids, labels] = kmeans2(data=z_store, k=k, iter=10)
	print centroids
	print labels
	
	fig1 = plt.figure(figsize=(20, 10))
	ax1 = fig1.add_subplot(1,1,1)
	
	ax1.hist(labels, k)
	
	fig1.savefig(results_folder + '/' + 'k_means_histogram.png', dpi=100)
	
	# compute transition probability matrix
	# also find average and standard deviation of time it remains in each cluster
	
	transition_matrix = np.zeros((k, k))
	
	for row in range(1, z_store.shape[0]):
		transition_matrix[labels[row - 1], labels[row]] += 1
	
	print transition_matrix
	
	for row in range(k):
		transition_matrix[row, :] = transition_matrix[row, :] * (1.0 / np.sum(transition_matrix[row, :]))
	print transition_matrix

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
	
	
	
	
	
	

	
	