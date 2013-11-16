

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.algorithms.algorithm import Algorithm

from net.data_sources.sample_inits import init_data_source_artificial, init_data_source_real, init_data_source_random
from net.networks.sample_inits import init_net_real_data, init_net_artificial_data, init_net_artificial_data_backup
from net.net_utils.set_results_folder import results_folder
from net.interfaces import trading_interface_historical


class ParallelEncoderZeroCrossingAlgorithm(Algorithm):
    def __init__(self, data_source, trading_index=0):
        super(ParallelEncoderZeroCrossingAlgorithm, self).__init__(data_source)

        self._trading_index = trading_index
        self._max_time = self._max_time - 1

    def step(self, holding, holding_time):
        current_price = self._data_source.get_current_value(self._trading_index)
        future_price = self._data_source.get_future_value(self._trading_index, steps_ahead=self._steps_ahead)

        action = None

        if holding and holding_time > self._steps_ahead - 1:
            action = 'close'

        if (not holding) and future_price / current_price > 1.0 + self._seek_ratio:
            action = 'buy'

        if (not holding) and future_price / current_price < 1.0 - self._seek_ratio:
            action = 'short_sell'

        return action, self._trading_index

    def finalize_outputs(self):
        pass


def test_parallel_encoders_alg():
    """
    this function will test vectorized encoders on some data
    - show pulse sequence
    - show sampled reconstruction (at switching points)
        plot with signal
    - show continuous reconstruction
        plot with signal
    - show simple prediction of signal
        plot with signal
    """
    num_units = 200
    T = 23400 * 1
    #T = 5000 * 2
    prediction_scale = 100.0

    #data_source_0, data_index, initial_data = init_data_source_artificial(offset=10.0)

    data_source_0, data_index, initial_data = init_data_source_real()
    #data_source_0, data_index, initial_data = init_data_source_random()

    #net, bandwidth = init_net_artificial_data_backup(num_units, initial_data, T)
    net, bandwidth = init_net_artificial_data(num_units, initial_data, T)
    #[net, bandwidth] = init_net_real_data(num_units, initial_data, T)

    trading_interface_0 = trading_interface_historical(data_source_0, use_commissions=False)

    norm_sum_z = None
    last_norm_sum_z = None

    next_step_buy = False
    next_step_short_sell = False

    for t in range(0, T):
        if t % 23400 == 1:
            net.reset_encoders(data_source_0.get_current_value(data_index))

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))

        last_norm_sum_z = norm_sum_z
        norm_sum_z = sum_z * (1.0 / num_units)
        if last_norm_sum_z is None:
            last_norm_sum_z = norm_sum_z

        if data_source_0.t % 23400 == 23395:
            trading_interface_0.close()

        do_not_trade = True

        if data_source_0.t % 23400 > 300 and data_source_0.t % 23400 < 23380:
            do_not_trade = False

        #if data_source_0.t%23400 == 0:
        #    self.encoder = self._init_encoder()

        if next_step_buy:
            print [t, np.mean(trading_interface_0.ratios), np.prod(trading_interface_0.ratios)]

            trading_interface_0.close()
            trading_interface_0.buy(data_index)

        if next_step_short_sell:
            print [t, np.mean(trading_interface_0.ratios), np.prod(trading_interface_0.ratios)]

            trading_interface_0.close()
            trading_interface_0.short_sell(data_index)

        # or trading_interface_0.get_holding_time() > 160:
        if data_source_0.t % 23400 == 23998:
            trading_interface_0.close()

        next_step_buy = False
        next_step_short_sell = False

        if norm_sum_z > 0.0 and last_norm_sum_z <= 0.0 and not do_not_trade:
            #next_step_buy=True
            next_step_short_sell = True

        if norm_sum_z < 0.0 and last_norm_sum_z >= 0.0 and not do_not_trade:
            #next_step_short_sell=True
            next_step_buy = True

        data_source_0.step()

    add_data = None
    pf = None

    #net.print_z_store_to_file(folder=results_folder, postfix=None)

    ratios = trading_interface_0.ratios
    ratio_times = trading_interface_0.ratio_times

    if len(ratios) > 0:
        print 'Num RT trades: ' + str(len(ratios))
        print 'Mean Ratios: ' + str(np.mean(ratios))
        print 'Prod Ratios: ' + str(np.prod(ratios))
        print 'Median Ratios: ' + str(np.median(ratios))
        print 'Max Ratios: ' + str(np.amax(ratios))
        print 'Min Ratios: ' + str(np.amin(ratios))
        ratios = np.array(ratios)
        print 'Prop ratios > 1.0: ' + str(len(ratios[np.nonzero(ratios > 1.0)]) * 1.0 / (len(ratios) * 1.0))
        print 'Prop ratios < 1.0: ' + str(len(ratios[np.nonzero(ratios < 1.0)]) * 1.0 / (len(ratios) * 1.0))
        print 'Prop ratios = 1.0: ' + str(len(ratios[np.nonzero(ratios == 1.0)]) * 1.0 / (len(ratios) * 1.0))
        #print 'Final/initial price: '+str(final_price/initial_price)
        print 'mean holding time: ' + str(np.mean(np.diff(ratio_times)))
        print 'median holding time: ' + str(np.median(np.diff(ratio_times)))

    #if len(ratio_times>0):
    #    print 'min holding time: '+str(np.min(np.diff(ratio_times)))
    #    print 'max holding time: '+str(np.max(np.diff(ratio_times)))

    file_name = 'ratios_'

    fig1 = plt.figure(figsize=(14, 8))

    ax1 = fig1.add_subplot(1, 1, 1)
    ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
    ax1.axhline(y=1.0)

    fig1.savefig(results_folder + '/' + file_name + '.png', dpi=100)

    data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)

    #net.plot_pulse_sequence(folder=results_folder, unit=0, start_time=0, end_time=T, postfix=None)

    net.plot_sampled_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                    additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

    net.plot_continuous_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                    additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

    net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T,
                                    additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

    net.plot_prediction_from_sum(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1),
                                    start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)

    net.plot_prediction_from_unit(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1),
                                    unit=0, start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)

    net.plot_normalized_derivative_from_sum(folder=results_folder, start_time=0, end_time=T,
                                    additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1))


# ************ Main ************
if __name__ == "__main__":
    test_parallel_encoders_alg()
