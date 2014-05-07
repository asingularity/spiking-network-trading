# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from net.prediction_routines.im_predict_routine import ImPredictionRoutine
from net.net_utils.set_results_folder import results_folder


if __name__ == '__main__':
    dat = np.loadtxt('DATA/data/MackyG17.dat')
    outpath = results_folder

    p_output = []
    actual_output = []
    predict_steps = 50
    max_time = 900

    p_routine = ImPredictionRoutine(params_dict={'predict_steps_ahead': predict_steps, 'im_pixels': 60, 'num_training_points': 400}, max_time=max_time)

    # plot actual, ideal output
    fig = plt.figure(figsize=(20, 10))
    ax = fig.add_subplot(1, 1, 1)

    for t in range(max_time):
        p_routine_output = p_routine.step(dat[t], dat[t])
        if p_routine_output is not None:
            p_output.append(p_routine_output)
            actual_output.append(dat[t + predict_steps])

        if t % 10 == 0:
            print 't=' + str(t)

        if t % 100 == 0:
            ax.cla()
            ax.plot(p_output, 'b.-')
            ax.plot(actual_output, 'k.-')
            ax.set_ylim([0.4, 1.6])
            Filename = outpath + '/prediction_' + str(predict_steps) + '_steps.png'
            fig.savefig(Filename, dpi=100)

    plt.close()
