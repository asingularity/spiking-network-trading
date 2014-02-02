import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from math import sin, pi

from net.net_utils.set_results_folder import results_folder
from net.networks.parallel_delayed_encoder_network import ParallelDelayedEncoderNetwork

import numpy as np

# set random seeds for reproducibility
import random
random.seed(0)
np.random.seed(0)


# ******* INITIAL CONDITIONS!!! ***********
# is tau for encoders really the same as quarter wavelength of smallest for this example?
# predict time is same?
# isnt encoder tau less??


def get_params_dict():

    BW = 0.0973
    fp = 0.1946
    du_max = 0.2245

    b = 1
    g1 = 1

    m = (1.0 - BW / fp)
    b_star = du_max / m
    delta_star = b_star / (4.0 * fp)

    # print 'm: ' + str(m)
    # print 'b_star: ' + str(b_star)
    # print 'delta_star: ' + str(delta_star)

    g3 = g1 * (b_star / b)
    #delta = g1 * delta_star
    tau = delta_star / b_star

    print 'tau: ' + str(tau)
    # print 'b: ' + str(b)
    # print 'g3: ' + str(g3)

    params_dict = {}
    params_dict['tau'] = tau
    params_dict['nonlinearity_threshold'] = b
    params_dict['feedback_gain'] = g3

    params_dict['num_units'] = 100  # 100, 200 work, 400 fails
    params_dict['dt'] = 0.02

    return params_dict


f1 = 0.0127
f2 = 0.051
f3 = 0.0973

period1 = 1.0 / f1
period2 = 1.0 / f2
period3 = 1.0 / f3

print 'period1: ' + str(period1)
print 'period2: ' + str(period2)
print 'period3: ' + str(period3)


def f(t):
    # signal parameters

    a1 = 0.4145
    a2 = 0.235
    a3 = 0.19

    aDC = 0.085

    #return a1 * sin((t / period3) * 2.0 * pi)
    return aDC + a1 * sin((t / period1) * 2.0 * pi) + a2 * sin((t / period2) * 2.0 * pi) + a3 * sin((t / period3) * 2.0 * pi)


def test_parallel_delayed_encoder_network(make_plots):
    params_dict = get_params_dict()
    n = ParallelDelayedEncoderNetwork(params_dict)

    x = []
    y = []
    dy = []
    predicted_signal = []

    max_t = 1000.0
    plot_t = [max_t - 100.0, max_t]

    plot_t[0] = int(plot_t[0] / params_dict['dt'])
    plot_t[1] = int(plot_t[1] / params_dict['dt'])

    for t_step in range(0, int(max_t / params_dict['dt'])):
        t = t_step * params_dict['dt']
        y_value = f(t)

        df, predicted_signal_value, _ = n.step(input_signal_value=y_value)
        x.append(t)
        y.append(y_value)
        dy.append(df)
        predicted_signal.append(predicted_signal_value)

    assert abs((predicted_signal[-1] - (-0.0135465069129)) / predicted_signal[-1]) < 1.0e-8

    if make_plots:
        fig = plt.figure(figsize=(20, 10))
        ax = fig.add_subplot(1, 1, 1)
        ax.plot(x[plot_t[0]:plot_t[1]], y[plot_t[0]:plot_t[1]], 'k-')
        ax.plot(x[plot_t[0]:plot_t[1]], dy[plot_t[0]:plot_t[1]], 'b-')
        ax.plot(x[plot_t[0]:plot_t[1]], predicted_signal[plot_t[0]:plot_t[1]], 'r-')

        ax.set_ylim([-1.1, 1.1])

        Filename = results_folder + '/temp.png'
        fig.savefig(Filename, dpi=100)
        plt.close()


def test_cascade_parallel_delayed_encoder_network():
    pass
    #n = CascadeParallelDelayedEncoderNetwork(params_dict={'tau': 64,
    #                                               'nonlinearity_threshold': 1.0,
    #                                               'num_units_per_layer': 10,
    #                                               'num_layers': 1,
    #                                               'feedback_gain': 0.1})


if __name__ == '__main__':

    make_plots = True

    test_parallel_delayed_encoder_network(make_plots)

    #test_cascade_parallel_delayed_encoder_network()
