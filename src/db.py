import psycopg2
import configparser

''' 
If you get an error "pg_config executable not found" when installing psycopg2, brew 
install postgresql first.
'''


def create_connection(config):
    try:
        connection = psycopg2.connect(user=config['DATABASE']['USER'],
                                      password=config['DATABASE']['PASSWORD'],
                                      host=config['DATABASE']['HOST'],
                                      port=config['DATABASE']['PORT'],
                                      database=config['DATABASE']['DB'])

        cursor = connection.cursor()
        # Print PostgreSQL version
        cursor.execute("SELECT version();")
        record = cursor.fetchone()
        print("You are connected to - ", record, "\n")

        cursor.execute(''' CREATE TABLE IF NOT EXISTS checkin 
        ( ID integer NOT NULL PRIMARY KEY,
          Timestamp integer NOT NULL,
          informa varchar(20) NOT NULL
        );''')

        cursor.execute('''INSERT INTO checkin
        VALUES (1, 1245324212, 'Visitor'),
               (2, 1245344212, 'Relative'),
               (3, 1245424212, 'Visitor'),
               (4, 1245524212, 'Interviewee')
        ;''')

        connection.commit()

        cursor.execute(''' SELECT informa FROM checkin;''')

        order_records = cursor.fetchall()
        print(order_records, "\n")

        cursor.close()
        connection.close()
        print("PostgreSQL connection is closed")

    except (Exception, psycopg2.Error) as error:
        print("Error while connecting to PostgreSQL", error)


def main():
    config = configparser.ConfigParser()
    config.read('conf/config.ini')
    create_connection(config)


if __name__ == "__main__":
    main()
