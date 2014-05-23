
import pymysql as sql
import numpy as np

from net.options_data_sources.options_data_source import OptionsDataSource

conn = sql.connect(host="10.0.1.7", port=3306, user="remoteuser", passwd="make34money4644", db="money")


class OptionsDataSourceHistoricalMysql(OptionsDataSource):
    def __init__(self, params_dict):
        '''
            'date_start': '2014-05-14'
            'date_end': '2014-05-15'
            'cache_symbol': 'IWM'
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

        self._date_start = params_dict['date_start']
        self._date_end = params_dict['date_end']

        # set max time
        # NEED TO SET FROM DATA

        # set current time
        self._time_step = 0

        # store data as it is fetched for plotting
        # fill in missing time steps (with previous value?) - how to do this? where in class?

    def get_max_time(self):
        '''
            must be overridden
        '''

        a=0
        # THIS HACK BELOW MUST BE FIXED!!!!!!!!


        return 2 * 23400

    def get_time_step(self):
        '''
        '''

    def step(self):
        '''
        '''
        self._time_step += 1

    def get_current_value_list(self, symbol_list):
        '''
            THIS DOES NOT HAVE TO BE OVERRIDDEN
            FILL IN MISSING VALUES and return an array

            req = 'select close from tickdata where symbol = "IWM" and data_date <= "2014-05-14 06:30:00" + interval 1543 second order by data_date desc limit 100'
        '''
        return_data = np.zeros(len(symbol_list))
        k = 0
        for symbol in symbol_list:
            query = 'select close from tickdata where symbol = "IWM" and date(data_date) = "' + self._date_start + '" + interval ' + str(self._time_step) + ' second order by data_date desc limit 1'
            res = self._cur.execute(query)
            if res == 0:
                print 'MISSING DATA'
            else:
                r = self._cur.fetchall()
                return_data[k] = r[0]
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
