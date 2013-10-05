# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
		
# ************ trading_interface: Buy/Sell ************

class trading_interface(object):
	def __init__(self):
		pass
	
class trading_interface_historical(trading_interface):
	def __init__(self, data_source, use_commissions=False):
	# only requires DataSource because this is historical data: must read price from DataSource
		self.data_source = data_source
		
		self.use_commissions = use_commissions
		self.spread_amount = 0.01
		self.shares = 100
		
		self.holding = False
		self.short_sell_now = False
		
		self.open_price = 0.0
		self.open_time = 0
		
		self.ratios = []
		self.ratio_times = []
	
	def step(self):
		self.data_source.step()
	
	def close(self):
		if self.holding:
			self.holding = False
			self.close_price = self.data_source.get_current_value(self.holding_data_index)
		
			if self.short_sell_now:
				if self.use_commissions:
					commissions = max(0.01 * self.shares, 2.0)
					self.ratios.append( ( self.open_price * self.shares - commissions - self.spread_amount * self.shares) / ( self.close_price * self.shares )  )
					self.ratio_times.append(self.data_source.get_current_time())
				else:
					self.ratios.append(self.open_price / self.close_price)
					self.ratio_times.append(self.data_source.get_current_time())
			else:
				if self.use_commissions:
					
					commissions = max(0.01 * self.shares, 2.0)
					self.ratios.append( ( self.close_price * self.shares - commissions - self.spread_amount * self.shares) / ( self.open_price * self.shares )  )
					self.ratio_times.append(self.data_source.get_current_time())
				else:
					self.ratios.append(self.close_price / self.open_price)
					self.ratio_times.append(self.data_source.get_current_time())
				
	def buy(self, data_index):
		# DELAY- need to incorporate delay for buy/sell into this scheme.
		
		# !!! TIME- how does this class know time step? from data source?? !!!
		#	!!! -- this class should not be responsible for storing ratios and other data. !!!
		#		(for storing open/close times)
		
		# ERROR- needs to try/fail if already holding. Or Default:
		self.close()
		self.holding_data_index = data_index
		
		self.holding = True
		self.short_sell_now = False
		
		self.open_price = self.data_source.get_current_value(data_index)
		self.open_time = self.data_source.get_current_time()
	
	def short_sell(self, data_index):
		self.close()
		self.holding_data_index = data_index
		
		self.holding = True
		self.short_sell_now = True
		
		self.open_price = self.data_source.get_current_value(data_index)
		self.open_time = self.data_source.get_current_time()
		
	def get_holding(self):
	# return true/false
		return self.holding
	
	def get_holding_time(self):
		if self.holding:
			return self.data_source.get_current_time() - self.open_time
		else:	
			return -1
			
	def get_last_trade_ratio(self):
		return self.ratios[-1]

	def get_all_trade_ratios(self):
		return self.ratios


class trading_interface_realtime_mysql(trading_interface):
	# REFER TO MATLAB INTERFACE CODE!
	
	
	def __init__(self, data_source, use_commissions=False):
	# only requires DataSource because this is historical data: must read price from DataSource
		self.data_source = data_source
		
		self.use_commissions = use_commissions
		self.spread_amount = 0.01
		self.shares = 100
		
		self.holding = False
		self.short_sell_now = False
		
		self.open_price = 0.0
		self.open_time = 0
		
		self.ratios = []
		self.ratio_times = []
	
	def step(self):
		self.data_source.step()
	
	def close(self):
		if self.holding:
			self.holding = False
			self.close_price = self.data_source.get_current_value(self.holding_data_index)
		
			if self.short_sell_now:
				if self.use_commissions:
					commissions = max(0.01 * self.shares, 2.0)
					self.ratios.append( ( self.open_price * self.shares - commissions - self.spread_amount * self.shares) / ( self.close_price * self.shares )  )
					self.ratio_times.append(self.data_source.get_current_time())
				else:
					self.ratios.append(self.open_price / self.close_price)
					self.ratio_times.append(self.data_source.get_current_time())
			else:
				if self.use_commissions:
					
					commissions = max(0.01 * self.shares, 2.0)
					self.ratios.append( ( self.close_price * self.shares - commissions - self.spread_amount * self.shares) / ( self.open_price * self.shares )  )
					self.ratio_times.append(self.data_source.get_current_time())
				else:
					self.ratios.append(self.close_price / self.open_price)
					self.ratio_times.append(self.data_source.get_current_time())
				
	def buy(self, data_index):
	
		# req = ['insert into order_req(symbol,buy_1_sell_0,shares,date_req_placed) VALUES(''' symbol ''',1,' num2str(shares) ',now())'];
    
	
		# DELAY- need to incorporate delay for buy/sell into this scheme.
		
		# !!! TIME- how does this class know time step? from data source?? !!!
		#	!!! -- this class should not be responsible for storing ratios and other data. !!!
		#		(for storing open/close times)
		
		# ERROR- needs to try/fail if already holding. Or Default:
		self.close()
		self.holding_data_index = data_index
		
		self.holding = True
		self.short_sell_now = False
		
		self.open_price = self.data_source.get_current_value(data_index)
		self.open_time = self.data_source.get_current_time()
	
	def short_sell(self, data_index):
		# req = ['insert into order_req(symbol,buy_1_sell_0,shares,date_req_placed) VALUES(''' symbol ''',0,' num2str(shares) ',now())'];
    
		self.close()
		self.holding_data_index = data_index
		
		self.holding = True
		self.short_sell_now = True
		
		self.open_price = self.data_source.get_current_value(data_index)
		self.open_time = self.data_source.get_current_time()
		
	def get_holding(self):
	# return true/false
		return self.holding
	
	def get_holding_time(self):
		if self.holding:
			return self.data_source.get_current_time() - self.open_time
		else:	
			return -1
			
	def get_last_trade_ratio(self):
		return self.ratios[-1]

	def get_all_trade_ratios(self):
		return self.ratios



if __name__ == '__main__':
	pass











