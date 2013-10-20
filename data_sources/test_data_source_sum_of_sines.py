from math import pi

from data_source_sum_of_sines import data_source_sum_of_sines
from net.set_results_folder import results_folder

if __name__ == '__main__':
	
	amplitude_list = [1.0] #, 1.0, 1.0]
	period_list = [10.0] #, 30.0, 100.0]
	phase_list = [0.0]
	num_points = 100
	
	data_source_1 = data_source_sum_of_sines(amplitude_list, period_list, phase_list, num_points)
	data_source_1.plot_all_data(folder=results_folder)
		
			
			
