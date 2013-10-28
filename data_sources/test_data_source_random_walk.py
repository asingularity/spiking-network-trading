from math import pi

from data_source_random_walk import data_source_random_walk
from net.set_results_folder import results_folder

if __name__ == '__main__':
	
	num_points = 1000
	
	data_source_1 = data_source_random_walk(num_points)
	data_source_1.plot_all_data(folder=results_folder)
		
			
			
