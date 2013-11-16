
#import MySQLdb as sql
import pymysql as sql
import datetime



def test_buy():
    #conn = sql.connect('localhost', 'root', 'make34money4644', 'money')
    conn = sql.connect (host = "127.0.0.1", port = 3306, user = "root", passwd = "make34money4644", db = "money")
    #conn = sql.connect (host = "localhost", port = 3306, user = "root", passwd = "make34money4644", db = "money")

    print conn
    cur = conn.cursor()
    symbol = "SPY"
    shares = 100

    # v = (True, -3, 123456789012, 5.7, "hello'\" world", u"Espa\xc3\xb1ol", "binary\x00data".encode(conn.charset), datetime.date(1988,2,2), datetime.datetime.now(), datetime.timedelta(5,6), datetime.time(16,32), time.localtime())
    # c.execute("insert into test_datatypes (b,i,l,f,s,u,bb,d,dt,td,t,st) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", v)

    v = (symbol, 1, shares, datetime.datetime.now()) #, #now())
    #res=cur.execute("insert into order_req (symbol,buy_1_sell_0,shares,date_req_placed) values (%s,%s,%s,%s)", v)

    res=cur.execute("insert into order_req (symbol,buy_1_sell_0,shares,date_req_placed) values (\'"+symbol+"\',0,100,now())")

    r=cur.fetchall()
    print res
    #print cur
    for r in cur:
       print r



    #while(1):
    #    pass
    conn.commit()
    cur.close()

    conn.close()

if __name__=='__main__':
    print 'hello'

    test_buy()



#
#    B = A.reshape((12, 1))
#    >>> A
# array([[  3.,   4.,   0.],
#       [  0.,  -1.,   3.],
#       [ -3.,   0.,  14.],
#       [  0.,  -9.,   0.]])
#        each row above is activity of all units at particular time in past
#
#    >>> B
# array([[  3.], (from unit 0 with delay 1)
#       [  4.], (from unit 1 with delay 1) *
#       [  0.], (from unit 2 with delay 1)
#       [  0.], (from unit 0 with delay 2)
#       [ -1.], (from unit 1 with delay 2) *
#       [  3.], (from unit 2 with delay 2)
#       [ -3.], (from unit 0 with delay 3)
#       [  0.], (from unit 1 with delay 3) *
#       [ 14.], (from unit 2 with delay 3)
#       [  0.], (from unit 0 with delay 4)
#       [ -9.], (from unit 1 with delay 4) *
#       [  0.]]) (from unit 2 with delay 4)
#
#
#    self.W = 2.0 * np.random.random((self.num_units, self.num_units * self.max_delay)) + self.weight_offset
#        each row of W is weights from all units with all delays, to one particular unit


# if instead, we use alpha functions,
#     instead of I = W * (1 for spike, 0 for no spike)

# what we need is a last_active_time matrix and flattened array

#     when calculating input:

#     when neuron spikes:

#     roll matrix:



# step network (includes output/feedback neuron)
# TODO: should this happen before/after interface/data is stepped?


#if learn is not None:
#    if learn is True:
#        self._learn_desired_spike()
#    else:
#        self._learn_actual_spike()






