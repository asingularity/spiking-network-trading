from math import pi

from data_source_sum_of_sines import data_source_sum_of_sines
from net.set_results_folder import results_folder

if __name__ == '__main__':

    amplitude_list = [1.0, 0.5, 0.3]
    period_list = [50.0, 73.0, 88.0]
    phase_list = [pi/2.0, 1.1*pi/4.0, 0*pi]
    num_points = 1000
    offset = 1.0

    data_source_1 = data_source_sum_of_sines(amplitude_list, period_list, phase_list, offset, num_points)
    data_source_1.plot_all_data(folder=results_folder)



