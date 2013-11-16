
from math import pi

from net.data_sources.data_source_file import data_source_file
from net.data_sources.data_source_sum_of_sines import data_source_sum_of_sines
from net.data_sources.data_source_random_walk import data_source_random_walk


# for real data:

def init_data_source_artificial(offset=0.0):

    data_index = 0

    amplitude_list = [1.0, 0.51, 0.12]
    period_list = [1501.0, 430.0, 715.0]
    phase_list = [pi / 2.0, 1.1 * pi / 4.0, 0 * pi]

    data_source_0 = data_source_sum_of_sines(amplitude_list, period_list, phase_list, offset, num_points=23400 * 20)

    initial_data = data_source_0.get_current_value(data_index)

    return [data_source_0, data_index, initial_data]


def init_data_source_real():
    #data_index = 4
    # 2 kind of
    #data_source_0 = data_source_file(['DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days',
    #                                   'DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
    #                                   'DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days',
    #                                   'DATA/PFE_21_days'], skip_steps=0)

    #data_index = 0
    # skip_steps = 2*23400 screws up 1 trade!!! 15 almost loses profit.
    #data_source_0 = data_source_file(['DATA/AAPL_20_days'], skip_steps=16 * 23400) #0*23400)

    data_index = 0
    data_source_0 = data_source_file(['DATA/SPY_20_days'], skip_steps=10 * 23400)

    initial_data = data_source_0.get_current_value(data_index)

    return [data_source_0, data_index, initial_data]


def init_data_source_random():
    data_index = 0
    data_source_0 = data_source_random_walk(num_points=23400 * 20)

    initial_data = data_source_0.get_current_value(data_index)

    return [data_source_0, data_index, initial_data]
