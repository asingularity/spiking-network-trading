import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.net_utils.set_results_folder import results_folder


class recurrence_analyzer(object):
    '''
    runs any from a number of analysis, on a pair of data:
        state_var_data - N rows * K columns
            N observations, K state variables
        signal_data - N elements
            signal we want to predict

    split this into a real_time_recurrence_analyzer and a base recurrence_analyzer where
        the base as the actual batch analysis codes
        and the real-time class updates the state_var_data and signal_data at each time step
        and calls the base class functions with subsets of this stored data (based on size of moving window history length)
        base class: recurrence plot, find_predicted_ratio, analyze_predicted_trajectories

    this way it lends itself to any kind of analysis immediately
    '''

    def __init__(self):
        pass

    def run_code_list(self, state_var_data):
        z_store[np.nonzero(z_store < 0)] = 0

        code_list = np.zeros(z_store.shape[0])
        for row in range(z_store.shape[0]):
            v = BitArray(z_store[row, :])
            code_list[row] = v.uint

        print len(code_list)
        u = np.unique(code_list)
        print len(u)

    def run_k_means(self, state_var_data, k=3):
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


    def run_recurrence_based_signal_change_prediction(self, state_var_data, signal_data):
        pass

    def run_recurrence_based_state_var_prediction(self, state_var_data, signal_data):
        pass



