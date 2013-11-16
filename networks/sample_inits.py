
from net.networks.parallel_encoder_network import parallel_encoder_network

# for real data:

def init_net_real_data(num_units, initial_data, T):
    bandwidth = 0.1*(0.8/1024.0)

    net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2,
                                    max_inter_weight=0.0, bandwidth=bandwidth, pulse_rate=2.0 * bandwidth,
                                    max_deriv=0.001 * 0.07, data_0=initial_data,
                                    store_data_time=T)
    return [net, bandwidth]

def init_net_artificial_data_backup(num_units, initial_data, T):
    bandwidth = (20.0/1024.0) * 100.0

    net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2,
                                    max_inter_weight=0.0, bandwidth=bandwidth, pulse_rate=2.0 * bandwidth,
                                    max_deriv=0.005, data_0=initial_data,
                                    store_data_time=T)
    return [net, bandwidth]

def init_net_artificial_data(num_units, initial_data, T):
    bandwidth = (20.0/1024.0) * 0.1

    net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*0.25,
                                    max_inter_weight=0.0, bandwidth=bandwidth, pulse_rate=2.0 * bandwidth,
                                    max_deriv=0.0005, data_0=initial_data,
                                    store_data_time=T)
    return [net, bandwidth]