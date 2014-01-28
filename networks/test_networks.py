
from net.networks.parallel_delayed_encoder_network import ParallelDelayedEncoderNetwork


def test_parallel_delayed_encoder_network():
    n = ParallelDelayedEncoderNetwork(params_dict={'tau': 64,
                                                   'nonlinearity_threshold': 1.0, 
                                                   'num_units': 3, 
                                                   'feedback_gain': 0.1})
    
    print n._Win
    print n._Wr
    print n._Wout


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