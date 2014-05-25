
import pymysql as sql
import numpy as np

import net.net_utils.mysql_params as mysql_params
from net.options_data_sources.options_data_source import OptionsDataSource

conn = sql.connect(host=mysql_params.host, port=mysql_params.port, user=mysql_params.user, passwd=mysql_params.passwd, db=mysql_params.db)


class OptionsDataSourceHistoricalMysql(OptionsDataSource):
    def __init__(self, params_dict):
        '''
            'date_list': ['2014-05-14', '2014-05-15']
        '''
        super(OptionsDataSourceHistoricalMysql, self).__init__(params_dict)
        self._cur = conn.cursor()

        # if cache_symbol supplied, better to get all data from mysql at once
        # maybe it doesn't make sense to do this at once for all of the options, just the stock price
        # for now we assume it is there

        #self._cache_symbol = params_dict['cache_symbol']

        # res = cur.execute('select * from tickdata where symbol like "%IWM%" and date(data_date) >= "2014-05-14" and date(data_date) <= "2014-05-15" order by data_date asc')

        #res = cur.execute('select * from tickdata where symbol = "IWM" and date(data_date) >= "2014-05-14" and date(data_date) <= "2014-05-15" order by data_date asc')
        #r = self._cur.fetchall()

        self._date_list = params_dict['date_list']

        self._current_date = self._date_list[0]
        # set max time
        self._max_time_steps = len(self._date_list) * 23400

        if 'max_time_steps' in params_dict:
            if params_dict['max_time_steps'] is not None:
                assert params_dict['max_time_steps'] <= self._max_time_steps, 'ERROR: data length less than requested max time steps!'
                self._max_time_steps = params_dict['max_time_steps']

        # set current time
        self._current_day = 0
        self._time_step = 0
        self._time_step_in_day = 0

        # store data as it is fetched for plotting
        # fill in missing time steps (with previous value?) - how to do this? where in class?

    def get_max_time(self):
        '''
            must be overridden
        '''

        return self._max_time_steps

    def get_time_step(self):
        '''
        '''
        return self._time_step

    def get_time_step_in_day(self):
        '''
        '''
        return self._time_step_in_day

    def step(self):
        '''
        '''
        self._time_step += 1
        self._time_step_in_day += 1

        if self._time_step_in_day == 23400 and self._current_day + 1 < len(self._date_list):
            self._time_step_in_day = 0
            self._current_day += 1
            self._current_date = self._date_list[self._current_day]

        # update self._current_date
        # update self._time_step_in_day

    def get_current_value_list(self, symbol_list):
        '''
            THIS DOES NOT HAVE TO BE OVERRIDDEN
            FILL IN MISSING VALUES and return an array

            req = 'select close from tickdata where symbol = "IWM" and data_date <= "2014-05-14 06:30:00" + interval 1543 second order by data_date desc limit 100'
        '''
        return_data = np.zeros(len(symbol_list)) * np.nan
        k = 0
        for symbol in symbol_list:
            query = 'select close from tickdata where symbol = "' + symbol + '" and data_date = "' + self._current_date + ' 06:30:00" + interval ' + str(self._time_step_in_day) + ' second'
            res = self._cur.execute(query)
            if res == 0:
                pass
                #print 'MISSING DATA: ' + symbol + ' ' + str(self._current_date) + ', sec: ' + str(self._time_step_in_day)
            else:
                r = self._cur.fetchall()
                return_data[k] = r[0][0]
            k += 1

        return return_data

    def get_future_value_list(self, symbol_list, steps_ahead):
        '''
            THIS DOES NOT HAVE TO BE OVERRIDDEN
            FILL IN MISSING VALUES and return an array

            req = 'select close from tickdata where symbol = "IWM" and data_date <= "2014-05-14 06:30:00" + interval 1543 second order by data_date desc limit 100'
        '''
        return_data = np.zeros(len(symbol_list)) * np.nan
        k = 0
        for symbol in symbol_list:
            query = 'select close from tickdata where symbol = "' + symbol + '" and data_date = "' + self._current_date + ' 06:30:00" + interval ' + str(self._time_step_in_day + steps_ahead)
            query += ' second'

            res = self._cur.execute(query)
            if res == 0:
                print 'MISSING DATA: ' + symbol + ' ' + str(self._current_date) + ', sec: ' + str(self._time_step_in_day)
            else:
                r = self._cur.fetchall()
                return_data[k] = r[0][0]
            k += 1

        return return_data

    def get_past_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
            FILL IN MISSING VALUES before returning array
        '''

    def get_future_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
            should return None if no future values exist yet.
            FILL IN MISSING VALUES before returning array
        '''
