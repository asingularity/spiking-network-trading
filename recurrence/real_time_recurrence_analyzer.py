import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.net_utils.set_results_folder import results_folder
from net.recurrence.recurrence_analyzer import recurrence_analyzer

class real_time_recurrence_analyzer(recurrence_analyzer):
    def __init__(self, max_time, state_vector_size):
        '''
        two algorithms:
            find state vectors within some distance, use resulting vector trajectories (future vectors) to predict a trajectory of state
            find state vectors within some distance, estimate average ratio for current point based on
                statistics of ratios for these state vectors (future price / current price, given a prediction time)
                use this to make buy/sell decision in algorithm
        '''

        self.t = 0
        self._max_time = max_time
        self._state_vector_size = state_vector_size

        self._state_vector_history = np.zeros((max_time, state_vector_size))
        self._signal_data_history = np.zeros(max_time)

    def step_data(self, state_vector, signal_data):
        '''
        gets a state vector, and one-dimensional signal data to predict, as an input
        store it in internal memory
        '''

        self._last_state_vector = state_vector
        self._state_vector_history[self.t, :] = state_vector[:]
        self._signal_data_history[self.t] = signal_data

        self.t += 1

    def _plot_window(self, distance_entire_window, signal_data_entire_window_plus_window_to_current,
                     window_size, distance_threshold, future_signal_data_for_plot=None):
        '''
        x-axis should be absolute time
        plots distance
        should also plot signal data
        '''

        fig1 = plt.figure(figsize=(20, 10))
        ax1 = fig1.add_subplot(1,1,1)
        #print distance_entire_window
        ax1.plot(distance_entire_window, 'k-')
        #ax1.axhline(y=distance_threshold, color='red')
        ax1.set_ylim([np.amin(distance_entire_window) - 1.0, np.amax(distance_entire_window) + 1.0])
        #ax1.set_ylim(500, 1500)
        #ax2 = fig1.add_subplot(2,1,2)
        ax1.set_xlim([0, window_size])

        fig1.savefig(results_folder + '/' + 'distance_current_time_' + str(self.t) + '.png', dpi=100)
        plt.close(fig1)

    def plot_recurrence_distance(self, analysis_window, fig, ax1, ax2, future_signal_data_for_plot=None):
        '''
        plots distance (ax1) and signal (ax2)
        if future signal provided, plots that as well (in different color)
        shows NaN for distance for future
        '''

        ax1.cla()
        ax2.cla()

        # calculated distance
        window_absolute_times = np.arange(max(self.t - analysis_window, 0), self.t-1)
        window_state_vector_history = self._state_vector_history[window_absolute_times, :]


        ltemp = self._last_state_vector.copy()
        ltemp[np.nonzero(ltemp==0.0)] = -1.0
        scaling=abs(np.sum(ltemp))

        distance = np.sum(np.fabs(self._last_state_vector - window_state_vector_history), 1) * scaling

        ax1.plot(window_absolute_times, distance)
        ax2.plot(window_absolute_times, self._signal_data_history[window_absolute_times])

        #ax1.set_ylim([np.amin(distance) - 1.0, np.amax(distance) + 1.0])
        ax1.set_ylim([0.0, 300000.0])

        ax1.set_xlim([window_absolute_times[0], window_absolute_times[-1]])
        ax2.set_xlim([window_absolute_times[0], window_absolute_times[-1]])

        fig.savefig(results_folder + '/' + 'distance_current_time_' + str(self.t) + '.png', dpi=100)
        plt.close(fig)

    def do_signal_change_prediction(self, analysis_window, prediction_time, distance_threshold,
                                    plot_one_graph=False, plot_graphs=False, future_signal_data_for_plot=None):
        '''
        does the actual distance calculation, recurrence-based prediction
        '''

        # calculated distance
        window_absolute_times = np.arange(max(self.t - analysis_window - prediction_time, 0), self.t - prediction_time)
        window_state_vector_history = self._state_vector_history[window_absolute_times, :]

        distance = np.sum(np.fabs(self._last_state_vector - window_state_vector_history), 1)

        # find indices closest in distance
        window_indices_within_threshold = np.nonzero(distance < distance_threshold)[0]

        if window_indices_within_threshold.shape[0] > 0:
            window_absolute_times_within_threshold = window_absolute_times[window_indices_within_threshold]

            # find predicted_change average value
            t_signal_values = self._signal_data_history[window_absolute_times_within_threshold]
            t_p_signal_values = self._signal_data_history[window_absolute_times_within_threshold + prediction_time]

            predicted_change = np.mean(np.divide(t_p_signal_values, t_signal_values))
            stats =  window_indices_within_threshold.shape[0]

            if plot_one_graph:
                # this could be a real-time running display (movie)

                # plots one graph for entire window, showing data, and distance as two subplots
                # future data shown in red, for signal data if not none (cannot currently have future distance data so that is zero for future)
                # also plot a line for distance threshold on distance plot.
                # show vertical lines indicating window, and another vertical line indicating current time (if showing future data)

                distance_entire_window = distance
                signal_data_entire_window_plus_window_to_current = self._signal_data_history[window_absolute_times[0]:self.t]
                window_size = analysis_window

                self._plot_window(distance_entire_window, signal_data_entire_window_plus_window_to_current, window_size, distance_threshold, future_signal_data_for_plot)

            if plot_graphs:
                # plots one graph for each set of consecutive points, and one graph for current point if future_data_for_plot is not none
                #    plots a graph for distance, and a graph for the data, on one plot (two subplots)

                # use window_absolute_times_within_threshold, distance[window_indices_within_threshold],
                #        self._signal_data_history[window_absolute_times_within_threshold :  window_absolute_times_within_threshold + prediction_time]
                #        future_data_for_plot if it is not none (future data from current_time to current_time + prediction_time)

                # 0. make a folder for this point

                # TO_DO
                #mkdir

                # 1. find groups of indices for consecutive times

                list_window_absolute_times_within_threshold = list(window_absolute_times_within_threshold)
                list_window_absolute_times_within_threshold.append(list_window_absolute_times_within_threshold[-1]+100)
                group_end_indices = np.nonzero(np.diff(np.array(list_window_absolute_times_within_threshold)) - 1)[0]

                # 2. call plot function for each group of indices, with relevant data

                group_begin_index = 0
                for index in group_end_indices.shape[0]:
                    group_end_index = group_end_indices[index]

                    # TO_DO
                    #group_begin_absolute_time =
                    #group_end_absolute_time =

                    data_section_plus_predict = self._signal_data_history[group_begin_absolute_time : group_end_absolute_time + prediction_time]
                    # TO_DO
                    #distance_section_plus_predict = distance[ ]

                    self._plot_point_group(data_section_plus_predict, distance_section_plus_predict, distance_threshold)

                    group_begin_index = group_end_indices[index] + 1

                # 3. call plot function for current point + future values



        else:
            predicted_change = None
            stats = 0

        return [predicted_change, stats]


