# -*- coding: utf-8 -*-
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


def load_data_file(filename):
    dat = np.loadtxt(filename)
    dat -= np.amin(dat)
    dat = dat * 1.0 / np.amax(dat)
    return dat


def run_experiment(datafile_number, test_time_steps):
    if datafile_number == 0:
        dat = load_data_file('DATA/example_time_series/MackyG17.dat')
        params_dict={'predict_steps_ahead': 50, #50
                     'im_pixels': 60, #60 
                     'num_training_points': 800, #800 
                     'train_every_k_steps': 80, #80
                     'plot_images': False}
        
    elif data_file_number == 1:
        pass
    else:
        pass

    max_time = params_dict['num_training_points'] + params_dict['predict_steps_ahead'] + (params_dict['im_pixels'] - 1) * 2 + test_time_steps
    predict_steps = params_dict['predict_steps_ahead']
    p_routine = ImPredictionRoutine(params_dict, max_time=max_time)
    
    outpath = results_folder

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
        if t % 200 == 0:
            print 't=' + str(t)
            ax.cla()
            ax.plot(p_output, 'b.-')
            ax.plot(actual_output, 'k.-')
            ax.set_title(str(np.corrcoef(np.array([list(p_output), list(actual_output)]))))
            ax.axhline(y=0, color='g')
            #ax.set_ylim([0.4, 1.6])
            Filename = outpath + '/prediction_' + str(predict_steps) + '_steps.png'
            fig.savefig(Filename, dpi=100)

    p_output = np.array(p_output)
    actual_output = np.array(actual_output)
    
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
    Filename = outpath + '/prediction_' + str(predict_steps) + '_steps.png'
    fig.savefig(Filename, dpi=100)

    plt.close()   

def asd():
    max_time = 1500

    if False:
        predict_steps = 50
        dat = np.loadtxt('DATA/example_time_series/MackyG17.dat')
    if False:
        predict_steps = 50
        dat = np.zeros(20000)
        for t in range(20000):
            x = t * 1.5
            dat[t] = (sin(x * 0.1) * 0.5 * cos(x * 0.2) - 0.8 * sin(x * 0.35)) * (0.7 * sin(x * 0.17) + 0.1 * cos(x * 0.31) - 0.4 * sin(x * 0.06))
    if True:
        predict_steps = 16
        dat = []
        filter_timescale = 256
        ds = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 1 * 23400}, max_time=23400 * 10)
        for step in range(900):
            ds.step()
        for step in range(20000):
            ds.step()
            past_prices = ds.get_past_values(0, steps=filter_timescale)
            f_val = (np.sum(past_prices[filter_timescale / 2:filter_timescale]) - np.sum(past_prices[0:filter_timescale / 2]))
            dat.append(f_val)
            #print f_val
        dat = np.array(dat)

    dat -= np.amin(dat)
    dat = dat * 1.0 / np.amax(dat)

    outpath = results_folder

    p_output = []
    actual_output = []

    p_routine = ImPredictionRoutine(params_dict={'predict_steps_ahead': predict_steps, 'im_pixels': 60, 'num_training_points': 800, 'train_every_k_steps': 80}, max_time=max_time)

    # plot actual, ideal output
    fig = plt.figure(figsize=(20, 10))
    ax = fig.add_subplot(1, 1, 1)

    for t in range(max_time):
        p_routine_output = p_routine.step(dat[t], dat[t])
        if p_routine_output is not None:
            p_output.append(p_routine_output)
            actual_output.append(dat[t + predict_steps])

        if t % 200 == 0:
            print 't=' + str(t)
            ax.cla()
            ax.plot(p_output, 'b.-')
            ax.plot(actual_output, 'k.-')
            ax.set_title(str(np.corrcoef(np.array([list(p_output), list(actual_output)]))))
            ax.axhline(y=0, color='g')
            #ax.set_ylim([0.4, 1.6])
            Filename = outpath + '/prediction_' + str(predict_steps) + '_steps.png'
            fig.savefig(Filename, dpi=100)

    ax.cla()
    ax.plot(p_output, 'b.-')
    ax.plot(actual_output, 'k.-')
    ax.set_title(str(np.corrcoef(np.array([list(p_output), list(actual_output)]))))
    ax.axhline(y=0, color='g')
    #ax.set_ylim([0.4, 1.6])
    Filename = outpath + '/prediction_' + str(predict_steps) + '_steps.png'
    fig.savefig(Filename, dpi=100)

    plt.close()

if __name__ == '__main__':
    run_experiment(datafile_number=0, test_time_steps=600)
    
    
    
    
