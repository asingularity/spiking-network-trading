
import numpy as np
import os

from net.net_utils.set_results_folder import results_folder
from net.options_data_sources.options_data_source_historical_mysql import OptionsDataSourceHistoricalMysql

def print_mysql_data_to_file(filename, symbol_list, date_list, max_time_steps=None):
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
    new_data = np.zeros(len(symbol_list))    
    close = []
    
    for step in range(data_source.get_max_time()):
        new_data[:] = data_source.get_current_value_list(symbol_list)
        close.append(new_data[0])
        for k in range(len(symbol_list)):
            if np.isnan(new_data[k]):
                #if data_source.get_time_step_in_day() > 600:
                print 'missing data: ' + str(data_source._current_date) + ' ' + symbol_list[k] + ' ' + str(data_source.get_time_step_in_day())
        
        if step % 5850 == 0:
            print 'STEP: ' + data_source._current_date + ' ' + str(step)
        data_source.step()
    
    np.savetxt(results_folder + '/' + filename, np.array(close))

if __name__ == '__main__':
    
    date_list = ['2014-05-14', '2014-05-15', '2014-05-16', '2014-05-19', '2014-05-20', '2014-05-21', '2014-05-22']
    print_mysql_data_to_file(filename='IWM_7_days.dat', symbol_list=['IWM'], date_list=date_list)
