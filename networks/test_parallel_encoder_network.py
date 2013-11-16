

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.data_sources.sample_inits import init_data_source_artificial, init_data_source_real, init_data_source_random
from net.networks.sample_inits import init_net_real_data, init_net_artificial_data
from net.net_utils.set_results_folder import results_folder

def test_parallel_encoders():
    """
    this function will test vectorized encoders on some data
    - show pulse sequence
    - show sampled reconstruction (at switching points)
        plot with signal
    - show continuous reconstruction
        plot with signal
    - show simple prediction of signal
        plot with signal
    """
    num_units=1600
    #T = 20000
    T = 5000 * 2
    prediction_scale = 100.0

    #data_source_0, data_index, initial_data = init_data_source_artificial()
    data_source_0, data_index, initial_data = init_data_source_real()
    #data_source_0, data_index, initial_data = init_data_source_random()

    net, bandwidth = init_net_artificial_data(num_units, initial_data, T)
    #[net, bandwidth] = init_net_real_data(num_units, initial_data, T)

    for t in range(0, T):
        if t%23400 == 1:
            net.reset_encoders(data_source_0.get_current_value(data_index))

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))

        data_source_0.step()

    add_data = None
    pf = None


    net.print_z_store_to_file(folder=results_folder, postfix=None)


    data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)

    #net.plot_pulse_sequence(folder=results_folder, unit=0, start_time=0, end_time=T, postfix=None)
    net.plot_sampled_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
    net.plot_continuous_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
    net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
    net.plot_prediction_from_sum(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)
    net.plot_prediction_from_unit(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), unit=0, start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)

    net.plot_normalized_derivative_from_sum(folder=results_folder, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1))

# ************ Main ************
if __name__ == "__main__":
    test_parallel_encoders()

    # 20
    #test_parallel_encoders(num_units=180 * 4)
