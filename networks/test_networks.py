import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from math import sin, pi

from net.net_utils.set_results_folder import results_folder
from net.networks.parallel_delayed_encoder_network import ParallelDelayedEncoderNetwork


def test_parallel_delayed_encoder_network():
    n = ParallelDelayedEncoderNetwork(params_dict={'tau': 20,
                                                   'nonlinearity_threshold': 1.0,
                                                   'num_units': 1,
                                                   'feedback_gain': 1.0})

    print n._Wr
    print n._Wout

    x = []
    y = []
    dy = []

    period = 80.0

    for t in range(0, 500):
        y_value = sin((t / period) * 2.0 * pi)
        df, _, _ = n.step(input_signal_value=y_value)
        x.append(t)
        y.append(y_value)
        dy.append(df)

    fig = plt.figure(figsize=(20, 10))
    ax = fig.add_subplot(1, 1, 1)
    ax.plot(x, y, 'k-')
    ax.plot(x, dy, 'b-')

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

    test_parallel_delayed_encoder_network()

    #test_cascade_parallel_delayed_encoder_network()