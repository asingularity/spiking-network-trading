
import numpy as np
import os

from net.net_utils.set_results_folder import results_folder
from net.options_data_sources.options_data_source_historical_mysql import OptionsDataSourceHistoricalMysql

def print_mysql_data_to_file(filename_postfix, symbol_list, date_list, max_time_steps=None):
    '''
        filename should include path
    '''

    # create base_foldername if not exists
    base_output_folder = results_folder

    if not os.path.exists(base_output_folder):
        os.mkdir(base_output_folder)

    # initialize data source
    data_source = OptionsDataSourceHistoricalMysql(params_dict={'date_list': date_list, 'max_time_steps': max_time_steps})

    # step and save data for plotting
    data_for_plotting = np.zeros((data_source.get_max_time(), len(symbol_list)))
    new_data = np.zeros(len(symbol_list))    
    close = []
    
    for step in range(data_source.get_max_time()):
        new_data[:] = data_source.get_current_value_list(symbol_list)

        for k in range(len(symbol_list)):
            if np.isnan(new_data[k]):
                new_data[k] = -1
                
                #if data_source.get_time_step_in_day() > 600:
                #print 'missing data: ' + str(data_source._current_date) + ' ' + symbol_list[k] + ' ' + str(data_source.get_time_step_in_day())
        
        data_for_plotting[step, :] = new_data[:]
        
        if step % 5850 == 0:
            print 'STEP: ' + data_source._current_date + ' ' + str(step)
        data_source.step()
    
    k = 0
    for symbol in symbol_list:
        np.savetxt(results_folder + '/' + symbol + '_' + filename_postfix, data_for_plotting[:, k].flatten())
        k += 1

if __name__ == '__main__':
    
    date_list = ['2014-05-14', '2014-05-15', '2014-05-16', '2014-05-19', '2014-05-20', '2014-05-21', '2014-05-22']
    symbol_list = ["IWM", "IWM   140621P00106000", "IWM   140621C00106000", "IWM   140621P00107000",
                   "IWM   140621C00107000", "IWM   140621P00108000", "IWM   140621C00108000", 
                   "IWM   140621P00109000", "IWM   140621C00109000", "IWM   140621P00110000",
                   "IWM   140621C00110000", "IWM   140621P00111000", "IWM   140621C00111000",
                   "IWM   140621P00112000", "IWM   140621C00112000", "IWM   140621P00113000", 
                   "IWM   140621C00113000", "IWM   140621P00114000", "IWM   140621C00114000"]
    print_mysql_data_to_file(filename_postfix='_7_days.dat', symbol_list=symbol_list, date_list=date_list)
