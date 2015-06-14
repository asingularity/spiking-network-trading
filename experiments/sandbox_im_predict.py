# -*- coding: utf-8 -*-
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from math import sin, cos

from net.data_sources.data_source_file import DataSourceFile
from net.prediction_routines.im_predict_routine import ImPredictionRoutine
from net.net_utils.set_results_folder import results_folder

# run on following data, one function with good parameters for quarter-wave for each data file:
#    product of sines
#    MackyG17.dat
#    EXPTCHAO.DAT
#    Lorenz.dat
#    random_walk_7_days.dat_filtered_32.dat
#    IWM__7_days.dat_filtered_32.dat


def load_data_file(filename, normalize=False, skip_steps=0):
    dat = np.loadtxt(filename)
    if normalize:
        dat -= np.amin(dat)
        dat = dat * 1.0 / np.amax(dat)
    return dat[skip_steps::]


def run_experiment(exp_number, test_time_steps):
    if exp_number == 0:
        dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True)
        params_dict={'predict_steps_ahead': 50,
                     'im_pixels': 30,
                     'num_training_points': 800,
                     'train_every_k_steps': 80,
                     'd_length': 1,
                     'plot_images': True,
                     'plot_images_interval': 200}
    elif exp_number == 1:
         dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True)
         params_dict={'predict_steps_ahead': 50,
                      'im_pixels': 60,
                      'num_training_points': 1800,
                      'train_every_k_steps': 80,
                      'd_length': 2,
                      'plot_images': True,
                      'plot_images_interval': 200}
    elif exp_number == 2:
       #dat = load_data_file('DATA/example_time_series/EXPTCHAO.DAT', normalize=True)
       #dat = load_data_file('DATA/example_time_series/IWM__7_days.dat', normalize=True)
       dat = load_data_file('DATA/example_time_series/IWM__7_days.dat_filtered_32.dat', normalize=False, skip_steps=512)
       #dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True)
       #dat = load_data_file('DATA/example_time_series/random_walk_7_days.dat_filtered_32.dat', normalize=False, skip_steps=512)
       params_dict={'predict_steps_ahead': 8,  # 8 (good)
                    'im_pixels': 5,  # 20
                    'num_training_points': 800,  # 5000
                    'train_every_k_steps': 80,
                    'd_length': 4,
                    'plot_images': True,
                    'plot_images_interval': 200}
    elif exp_number == 3:
       #dat = load_data_file('DATA/example_time_series/EXPTCHAO.DAT', normalize=True)
       #dat = load_data_file('DATA/example_time_series/IWM__7_days.dat', normalize=True)
       #dat = load_data_file('DATA/example_time_series/IWM__7_days.dat_filtered_256.dat', normalize=False, skip_steps=512)
       #dat = load_data_file('DATA/example_time_series/MackyG17.dat', normalize=True)
       dat = load_data_file('DATA/example_time_series/random_walk_7_days.dat_filtered_256.dat', normalize=False, skip_steps=512)
       params_dict={'predict_steps_ahead': 8 * (256/32),  # 8 (good)
                    'im_pixels': 5,  # 20
                    'num_training_points': 800,  # 5000
                    'train_every_k_steps': 80,
                    'd_length': 4 * (256/32),
                    'plot_images': True,
                    'plot_images_interval': 200 * 8}
    elif exp_number == 4:
       dat = load_data_file('DATA/example_time_series/random_walk_7_days.dat_filtered_256.dat', normalize=False, skip_steps=512)
       params_dict={'predict_steps_ahead': 64,
                    'im_pixels': 64,
                    'num_training_points': 800,
                    'train_every_k_steps': 20,
                    'd_length': 2,
                    'plot_images': True,
                    'plot_images_interval': 200}
    else:
        pass

    plot_images_interval = 200 * 8

    max_time = params_dict['num_training_points'] + params_dict['predict_steps_ahead'] + (params_dict['im_pixels'] - 1) * params_dict['d_length'] * 2 + test_time_steps
    predict_steps = params_dict['predict_steps_ahead']
    p_routine = ImPredictionRoutine(params_dict, max_time=max_time)

    outpath = results_folder + '/sandbox_im_predict'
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
        if t % plot_images_interval == 0 and t > 0:
            print 't=' + str(t)

            ax.cla()
            ax.plot(p_output[-plot_images_interval::], 'b.-')
            ax.plot(actual_output[-plot_images_interval::], 'k.-')
            ax.plot(actual_output_past[-plot_images_interval::], 'g.-')
            ax.set_title(str(np.corrcoef(np.array([list(p_output[-plot_images_interval::]), list(actual_output[-plot_images_interval::])]))))
            ax.axhline(y=0, color='g')
            #ax.set_ylim([0.4, 1.6])
            Filename = outpath + '/t_' + str(t) + '_exp_' + str(exp_number) + '_prediction_' + str(predict_steps) + '_steps.png'
            fig.savefig(Filename, dpi=100)

            if len(p_output) > 1:

                p_output_T = np.array(p_output[-plot_images_interval::])
                actual_output_T = np.array(actual_output[-plot_images_interval::])
                actual_output_past_T = np.array(actual_output_past[-plot_images_interval::])

                corr_coef_future = np.corrcoef(np.array([list(p_output_T), list(actual_output_T)]))[0, 1]
                corr_coef_present = np.corrcoef(np.array([list(p_output_T), list(actual_output_past_T)]))[0, 1]

                error_future = np.sqrt(np.sum(np.multiply(p_output_T - actual_output_T, p_output_T - actual_output_T)))
                error_present = np.sqrt(np.sum(np.multiply(p_output_T - actual_output_past_T, p_output_T - actual_output_past_T)))

                corr_coef_ratio = corr_coef_future / corr_coef_present
                error_ratio = error_present / error_future

                corr_info = [corr_coef_future, corr_coef_present, corr_coef_ratio]
                errors_info = [error_future, error_present, error_ratio]

                print corr_info
                #print errors_info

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
    #ax.set_ylim([0.4, 1.6])
    Filename = outpath + '/exp_' + str(exp_number) + '_prediction_' + str(predict_steps) + '_steps.png'
    fig.savefig(Filename, dpi=100)

    plt.close()


if __name__ == '__main__':
    t_time_steps = 23400 * 6 #1600

    #run_experiment(exp_number=0, test_time_steps=t_time_steps)
    #run_experiment(exp_number=1, test_time_steps=t_time_steps)

    #run_experiment(exp_number=2, test_time_steps=t_time_steps)

    run_experiment(exp_number=3, test_time_steps=t_time_steps)
    #run_experiment(exp_number=4, test_time_steps=t_time_steps)

