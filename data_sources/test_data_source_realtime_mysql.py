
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
