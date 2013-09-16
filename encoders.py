import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ************ derivative encoder ************

# level=8
# dts=256
# fp=1/512
# Nday=3
# dtcut=128
# BW=fp/2
# dtp=108 (prediction time)
# uindMax=0.0002


# BW = 0.1 Hz
# fp = 0.2 Hz
# uindMax = |uin(t) / dt| max < 0.2245 V/sec
# 
# b = 1
# g1 = 1
# 
# m = (1-BW/fp) = 0.5
# bStar=uindMax/m = 0.4491
# deltaStar = bStar/(4*fp) = 0.5613
# 
# g3 = g1 * (bStar / b) = 0.4491
# delta = g1 * deltaStar = 0.5613

# TODO
#	guarantee minimum inter-spike distance here? need manual discarding of too soon spikes.
#	do we need to worry? we unlearn all real spikes anyways? but we still need to know what desired spike was?
#		no... problem is we need to know what current spike is for current real-time action

class derivative_encoder(object):
	def __init__(self, bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.0002):
		#specify: bandwidth (BW), pulse rate (fp), uindMax (max derivative)
		BW = bandwidth
		fp = pulse_rate
		uindMax = max_deriv
		
		# BW = 0.1 Hz
		# fp = 0.2 Hz
		# uindMax = |uin(t) / dt| max < 0.2245 V/sec
		
		b = 1.0
		g1 = 1.0
		
		m = (1-BW/fp) # = 0.5
		bStar=uindMax/m # = 0.4491
		deltaStar = bStar/(4*fp) #= 0.5613
		# 
		g3 = g1 * (bStar / b) # = 0.4491
		delta = g1 * deltaStar # = 0.5613
		
	def step(self, data):
		
		# [out, x_updated, z_updated]=
		# function(x_current, z_current, in, dt, gf1, g1, g3, b, delta)
		# 	% out- binary output, +1/-1
		# 	% x_updates - new state var x
		# 	% z_updates - updated z
		# 	% in- input
		# 	% gf1 >= 0
		# 	% g1 <> 0
		# 	% g3 > 0
		# 	% delta > 0
		# 
		# 	x_updated = (1-dt*gf1)*x_current-dt*g3*z_current
		# 	y_updated = x_updated+g1*in
		# 	x_pred=(1-1.5*dt*gf1)*x_current-1.5*dt*g3*z_current
		# 	y_pred=x_pred+g1*in
		# 	z_updated=z_current
		# 	z_updated(y_pred>=delta)=b
		# 	z_updated(y_pred<=-delta)=-b
		# 	out=z_updated
		# 
		# 
		
		# x_updated = (1-dt*gf1)*x_current-dt*g3*z_current
		# y_updated = x_updated+g1*in
		# x_pred=(1-1.5*dt*gf1)*x_current-1.5*dt*g3*z_current
		# y_pred=x_pred+g1*in
		# z_updated=z_current
		# z_updated(y_pred>=delta)=b
		# z_updated(y_pred<=-delta)=-b
		# out=z_updated
		
		
		spike = True
		spike_is_buy = True
		
		return [spike, spike_is_buy]
		
	def prev_spike_buy_is_valid(self):
		# return True if there has been at least one spike, so we have determined spike_is_buy at least once
		
		return False
		
		
# ************ Main ************
if __name__ == "__main__":
	pass
	
	# test encoder - look at spike train vs. data
	
	
	
	
	
	
	
	
	
	
	
	
	
	
		
		
		