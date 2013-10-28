
import numpy as np
from bitstring import BitArray

from net.net_utils.set_results_folder import results_folder


def test_recurrence_analysis(filename):
	"""
	1. get a distribution of code frequency of occurence
	"""
	
	z_store = np.loadtxt(filename)
	
	# -1 becomes 0
	z_store[np.nonzero(z_store < 0)] = 0
	
	code_list = np.zeros(z_store.shape[0])
	for row in range(z_store.shape[0]):
		v = BitArray(z_store[row, :])
		code_list[row] = v.uint
	
	print len(code_list)
	u = np.unique(code_list)
	print len(u)
	
	
if __name__ == '__main__':
	
	
	filename = 'z_store.txt'
	test_recurrence_analysis(results_folder + '/' + filename)