
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from net.options_data_sources.options_data_source import OptionsDataSource


class OptionsDataSourceHistoricalMysql(OptionsDataSource):
    def __init__(self, params_dict):
        '''
        '''
        super.init

    def get_max_time(self):
        '''
            must be overridden
        '''

    def step(self):
        '''
            must be overridden
        '''

    def get_past_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
        '''

    def get_future_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
        should return None if no future values exist yet.
        '''

    def finalize_outputs(self):
        if self._output_folder is not None:

            #self.plot_data(folder=self._output_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)
            self.plot_all_data(folder=self._output_folder, start_time=0)

    def plot_data(self, folder, data_row=0, start_time=0, end_time=-1, additional_data=None, additional_v_lines=None, normalize_data=False, postfix=None):

        if postfix is None:
            postfix = ''

        fig1 = plt.figure(figsize=(20, 10))
        ax1 = fig1.add_subplot(1, 1, 1)

        ax1.plot(self.all_data[data_row, start_time:end_time], 'b-')

        if additional_data is not None:
            ax1.plot(additional_data, 'r-')

        if additional_v_lines is not None:
            for t in additional_v_lines:
                ax1.axvline(x=t, color='g')

        fig1.savefig(folder + '/' + 'DataSource' + postfix + '.png', dpi=100)

    def plot_all_data(self, folder, start_time=0, end_time=None):
        if end_time is None and self._max_time is None:
            pass
        else:
            if end_time is None:
                end_time = self._max_time
            else:
                end_time = min(end_time, self._max_time)

            for r in range(self.all_data.shape[0]):
                self.plot_data(folder, data_row=r, start_time=start_time, end_time=end_time, postfix=str(r))
                plt.close('all')