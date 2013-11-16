import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.interfaces import trading_interface_historical
from net.recurrence.real_time_recurrence_analyzer import real_time_recurrence_analyzer
from net.net_utils.set_results_folder import results_folder

from net.data_sources.sample_inits import init_data_source_artificial, init_data_source_real, init_data_source_random
from net.networks.sample_inits import init_net_real_data, init_net_artificial_data


def test_recurrence_distance_plot():
    num_units=400 #4000 or 400
    analysis_window = 1000 #1000
    T = analysis_window + 40000 #10000

    plot_future_signal = False
    plot_future_signal_time = 256

    plot_every_k_step = 50

    # initialize data source

    #data_source_0, data_index, initial_data = init_data_source_artificial(offset=10.0)
    data_source_0, data_index, initial_data = init_data_source_real()
    #data_source_0, data_index, initial_data = init_data_source_random()

    # initialize encoder network

    net, bandwidth = init_net_artificial_data(num_units, initial_data, T)
    #net, bandwidth = init_net_real_data(num_units, initial_data, T)

    # initialize analyzer

    analyzer = real_time_recurrence_analyzer(max_time=T, state_vector_size=num_units)

    fig1 = plt.figure(figsize=(20, 10))
    ax1 = fig1.add_subplot(2,1,1)
    ax2 = fig1.add_subplot(2,1,2)


    # run loop
    for t in range(0, T):
        if t%200 == 0:
            print 'time: ' + str(t)
        if t%23400 == 1:
            net.reset_encoders(data_source_0.get_current_value(data_index))


        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
        analyzer.step_data(state_vector=z, signal_data=data_source_0.get_current_value(data_index))

        if plot_future_signal:
            future_signal_values = data_source_0.get_future_values(data_index, steps=plot_future_signal_time)
        else:
            future_signal_values = None

        # analysis_window
        if t > plot_every_k_step and t % plot_every_k_step == 0:
            analyzer.plot_recurrence_distance(analysis_window, fig1, ax1, ax2, future_signal_data_for_plot=future_signal_values)

        data_source_0.step()


    # print plots

    add_data = data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1)
    net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T, additional_data=add_data, postfix=None)



def test_recurrence_analysis():
    num_units=4000
    run_alg=False
    T = 10000
    prediction_time = 0 #128
    analysis_window = 1000 #4000
    distance_threshold = 4000.0
    enable_plot = True

    # initialize data source

    data_source_0, data_index, initial_data = init_data_source_artificial(offset=10.0)
    #data_source_0, data_index, initial_data = init_data_source_real()
    #data_source_0, data_index, initial_data = init_data_source_random()

    # initialize encoder network

    net, bandwidth = init_net_artificial_data(num_units, initial_data, T)

    # initialize analyzer

    analyzer = real_time_recurrence_analyzer(max_time=T, state_vector_size=num_units)

    if run_alg:
        ti = trading_interface_historical(data_source_0, use_commissions=False)

    # run loop
    plot_graphs = False
    for t in range(0, T):
        if t%500 == 0:
            print 'time: ' + str(t)
        if t%23400 == 1:
            net.reset_encoders(data_source_0.get_current_value(data_index))

        if t == analysis_window and enable_plot:
            plot_graphs = True

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
        analyzer.step_data(state_vector=z, signal_data=data_source_0.get_current_value(data_index))
        predicted_change, stats = analyzer.do_signal_change_prediction(analysis_window, prediction_time, distance_threshold = distance_threshold, plot_one_graph=plot_graphs)

        # actual_change_CHEATING = data_source_0.get_future_value(data_index, steps_ahead=prediction_time) / data_source_0.get_current_value(data_index)

        # running 1:
        # change_desired = 0.0001
        # running 2:
        change_desired = 0.001

        if stats > 0 and t > analysis_window and predicted_change > 1.0 + change_desired:

            #print 't: ' + str(t) + ', actual_change: ' + str(actual_change_CHEATING) +  ', predicted_change: ' + str(predicted_change) + ', stats: ' + str(stats)
            if run_alg and not ti.get_holding():
                ti.buy(data_index)

        if stats > 0 and t > analysis_window and predicted_change < 1.0 - change_desired:

            #print 't: ' + str(t) + ', actual_change: ' + str(actual_change_CHEATING) +  ', predicted_change: ' + str(predicted_change) + ', stats: ' + str(stats)
            if run_alg and not ti.get_holding():
                ti.short_sell(data_index)


        if run_alg and ti.get_holding_time() > prediction_time:
            ti.close()
            print [t, np.prod(ti.ratios), np.mean(ti.ratios)]


        data_source_0.step()


    # print plots

    add_data = data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1)
    net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T, additional_data=add_data, postfix=None)


    pass

if __name__ == '__main__':
    #test_recurrence_analysis()
    test_recurrence_distance_plot()







