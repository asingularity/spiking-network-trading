import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.net_utils.set_results_folder import results_folder


def test_recurrence_analysis(filename):
	"""
	1. get a distribution of code frequency of occurence
	2. construct a matrix? based on a distance measure?
	
	really what we want is the following:
		compute k-means and clusters
		compute transition probability
		
		then in next portion of data, compare to old
	
	something's not right-
	look at change in distance in bit patterns over time
	derivative of distance
	
	"""
	
	z_store = np.loadtxt(filename)
	
	# -1 becomes 0
	z_store[np.nonzero(z_store < 0)] = 0
	
	#code_list = np.zeros(z_store.shape[0])
	#for row in range(z_store.shape[0]):
		#v = BitArray(z_store[row, :])
		#code_list[row] = v.uint
	
	#print len(code_list)
	#u = np.unique(code_list)
	#print len(u)
	
	# compute k-means
	k=3
	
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
	
if __name__ == '__main__':
	
	
	filename = 'z_store.txt'
	test_recurrence_analysis(results_folder + '/' + filename)