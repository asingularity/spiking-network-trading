#import MySQLdb as sql
import pymysql as sql
import datetime

class db_connection(object):
    def __init__(self):
        pass

    def connect(self):
        self.conn = sql.connect (host = "127.0.0.1", port = 3306, user = "root", passwd = "make34money4644", db = "money")
