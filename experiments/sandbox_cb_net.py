# -*- coding: utf-8 -*-
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from math import sin, cos

from net.prediction_routines.static_spiking_net_predict_routine import StaticSpikingNetPredictionRoutine
from net.net_utils.set_results_folder import results_folder

# run on following data, one function with good parameters for quarter-wave for each data file:
#    product of sines
#    MackyG17.dat
#    EXPTCHAO.DAT
#    Lorenz.dat
#    random_walk_7_days.dat_filtered_32.dat
#    IWM__7_days.dat_filtered_32.dat

NUMSRC = 40 # hardcoded in cbcheck7.c
NUMRSVR = 6000
NUMSINK = 200

def load_data_file(filename, normalize=False, skip_steps=0):
    dat = np.loadtxt(filename)
    if normalize:
        dat -= np.amin(dat)
        dat = dat * 1.0 / np.amax(dat)
    return dat[skip_steps::]


def create_filtered_data_from_file(filename, filter_length, skip_steps=0):
    dat = np.loadtxt(filename)
    f_dat = np.zeros(len(dat))

    for k in range(filter_length, len(dat)):
        range_0 = [k - filter_length, k - filter_length / 2]
        range_1 = [k - filter_length / 2, k]
        f_dat[k] = np.sum(dat[range_1[0]:range_1[1]]) - np.sum(dat[range_0[0]:range_0[1]])

    f_dat = f_dat[skip_steps::]
    return f_dat


def run_experiment(exp_number, test_time_steps):
    if exp_number == 0:
        #dat = load_data_file('DATA/example_time_series/increase.dat', normalize=False)

        dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True) - 0.5

        #dat = create_filtered_data_from_file('DATA/example_time_series/MackyG17.dat', filter_length=64)
        #dat = dat * 1.0 / 4.8

        #dat = (load_data_file('DATA/example_time_series/IWM__7_days.dat_filtered_32.dat', normalize=True, skip_steps=512) - 0.5 )* 4.0

        print 'data stats, first 500 points: '
        print [len(dat), np.amin(dat[0:500]), np.amax(dat[0:500]), np.mean(dat[0:500])]
        params_dict = {'predict_steps_ahead': 10,  # 1
                       'embedding_m': 15,  # 15
                       'embedding_d': 4,  # 4
                       'training_window_steps': 1600,  # 800
                       'steps_between_training': 10,  # 10
                       'num_network_steps_per_input_step': 40,  # 20
                       'num_spiking_network_units': 400,  # 200
                       'debug_use_inputs': False,
                       'spectral_radius': 2.0,  # 1.0
                       'IF_C': 10.0,
                       'res_weight_scale': 2.0,
                       'res_weight_offset': -1.0,
                       'input_weight_scale': 1.0,
                       'input_weight_offset': -0.2,
                       'clear_network_after_every_step': False,
                       'step_multiplier': 2}
    elif exp_number == 1:
        dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True)
        params_dict = {'predict_steps_ahead': 50,
                        'num_training_points': 1800,
                        'train_every_k_steps': 80,
                        'delay_length_steps': 2,
                        'num_delayed_inputs': 10}
    elif exp_number == 2:
        #dat = load_data_file('DATA/example_time_series/EXPTCHAO.DAT', normalize=True)
        dat = load_data_file('DATA/example_time_series/IWM__7_days.dat_filtered_32.dat', normalize=False, skip_steps=512)
        params_dict = {'predict_steps_ahead': 32,
                       'num_training_points': 1800,
                       'train_every_k_steps': 80,
                       'delay_length_steps': 4,
                       'num_delayed_inputs': 10}
    elif exp_number == 3:
        dat = load_data_file('DATA/example_time_series/IWM__7_days.dat_filtered_32.dat', normalize=False, skip_steps=512)
        params_dict = {'predict_steps_ahead': 16,
                       'num_training_points': 1800,
                       'train_every_k_steps': 80,
                       'delay_length_steps': 8,
                       'num_delayed_inputs': 16}
    elif exp_number == 4:
        dat = load_data_file('DATA/example_time_series/random_walk_7_days.dat_filtered_256.dat', normalize=False, skip_steps=512)
        params_dict = {'predict_steps_ahead': 64,
                       'num_training_points': 1800,
                       'train_every_k_steps': 80,
                       'delay_length_steps': 16,
                       'num_delayed_inputs': 64}
    else:
        pass

    max_time = params_dict['training_window_steps'] + params_dict['predict_steps_ahead'] + params_dict['embedding_m'] * params_dict['embedding_d'] + test_time_steps
    predict_steps = params_dict['predict_steps_ahead']
    p_routine = StaticSpikingNetPredictionRoutine(params_dict, max_time=max_time)

    outpath = results_folder + '/sandbox_static_spiking_net'
    p_routine.set_output_folder(outpath)

    if not os.path.exists(outpath):
        os.mkdir(outpath)

    p_output = []
    actual_output = []
    actual_output_past = []

    fig = plt.figure(figsize=(20, 10))
    ax = fig.add_subplot(1, 1, 1)

    print 'max_time: ' + str(max_time)

    for t in range(max_time):
        p_routine_output = p_routine.step(dat[t], dat[t])
        if p_routine_output is not None:
            p_output.append(p_routine_output)
            actual_output.append(dat[t + predict_steps])
            actual_output_past.append(dat[t])
        if t % 50 == 0:
            p_routine.plot_results()
            print 't=' + str(t)
            ax.cla()
            ax.plot(p_output, 'b.-')
            ax.plot(actual_output, 'k.-')
            ax.set_title(str(np.corrcoef(np.array([list(p_output), list(actual_output)]))))
            ax.axhline(y=0, color='g')
            ax.set_ylim([-1.0, 1.0])
            Filename = outpath + '/exp_' + str(exp_number) + '_prediction_' + str(predict_steps) + '_steps.png'
            fig.savefig(Filename, dpi=100)

    p_routine.plot_results()
    p_output = np.array(p_output)
    actual_output = np.array(actual_output)

    #actual_output[np.nonzero(np.fabs(p_output) > 5.0)] = np.nan
    #p_output[np.nonzero(np.fabs(p_output) > 5.0)] = np.nan

    corr_coef_future = np.corrcoef(np.array([list(p_output), list(actual_output)]))[0, 1]
    corr_coef_present = np.corrcoef(np.array([list(p_output), list(actual_output_past)]))[0, 1]

    error_future = np.sqrt(np.sum(np.multiply(p_output - actual_output, p_output - actual_output)))
    error_present = np.sqrt(np.sum(np.multiply(p_output - actual_output_past, p_output - actual_output_past)))

    corr_coef_ratio = corr_coef_future / corr_coef_present
    error_ratio = error_present / error_future

    corr_info = [corr_coef_future, corr_coef_present, corr_coef_ratio]
    errors_info = [error_future, error_present, error_ratio]

    print corr_info
    print errors_info

    ax.cla()

    ax.plot(p_output, 'b.-')
    ax.plot(actual_output, 'k.-')
    ax.set_title(str(corr_info) + ' ' + str(errors_info))
    ax.axhline(y=0, color='g')
    ax.set_ylim([-1.0, 1.0])
    Filename = outpath + '/exp_' + str(exp_number) + '_prediction_' + str(predict_steps) + '_steps.png'
    fig.savefig(Filename, dpi=100)

    plt.close()


if __name__ == '__main__':
    t_time_steps = 200

    run_experiment(exp_number=0, test_time_steps=t_time_steps)
    #run_experiment(exp_number=1, test_time_steps=t_time_steps)
    #run_experiment(exp_number=2, test_time_steps=t_time_steps)
    #run_experiment(exp_number=3, test_time_steps=t_time_steps)
    #run_experiment(exp_number=4, test_time_steps=t_time_steps)

