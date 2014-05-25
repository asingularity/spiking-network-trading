
laptop = True

if laptop:
    host="localhost"
    port=3306
    user="root"
    passwd="money1"
    db="money"
else:
    host="10.0.1.7"
    port=3306
    user="remoteuser"
    passwd="make34money4644"
    db="money"


# import pymysql as sql
# conn = sql.connect (host = "10.0.1.7", port = 3306, user = "remoteuser", passwd = "make34money4644", db = "money")