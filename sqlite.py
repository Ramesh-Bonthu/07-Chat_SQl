import sqlite3

# to connect
connection = sqlite3.connect("student.db")

## to create cursor
cursor = connection.cursor()

## table information
table_info="""
    create table STUDENT(NAME VARCHAR(25),CLASS VARCHAR(25),SECTION VARCHAR(25),MARKS INT)
"""
cursor.execute(table_info)

## insert the rows
cursor.execute('''INSERT INTO STUDENT VALUES('RAMESH','ML','A',98)''')
cursor.execute('''INSERT INTO STUDENT VALUES('ANIL','ML','B',96)''')
cursor.execute('''INSERT INTO STUDENT VALUES('HANISH','DS','A',94)''')
cursor.execute('''INSERT INTO STUDENT VALUES('LOKESH','DS','A',92)''')
cursor.execute('''INSERT INTO STUDENT VALUES('THARUN','ML','A',90)''')

## TO display records
data = cursor.execute('''SELECT * FROM STUDENT''')

for row in data:
    print(row)

connection.commit()
connection.close()