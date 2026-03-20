import mysql.connector
from contextlib import contextmanager
from logging_setup import setup_logger

logger = setup_logger('db_helper')

@contextmanager
def db_cursor(commit=False):
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="sawlayetpar",
        database="expenses"
    )
    cursor = connection.cursor(dictionary=True)
    yield cursor
    if commit:
        connection.commit()
    cursor.close()
    connection.close()

# Fetch data only using date
def fetch_data(date):
    logger.info(f"fetch_spending_date called with {date}")
    with db_cursor() as cursor:
        cursor.execute("select * from spending where date = %s", (date,))
        spending = cursor.fetchall()
        return spending

# Insert data
def insert_data(date, category, amount, priority_level, payment_type, purchase_channel):
    logger.info(f"insert_spending called with date: {date}, category: {category}, amount: {amount}, "
                f"priority_level: {priority_level}, , payment_type: {payment_type}, purchase_channel:{purchase_channel}")
    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "insert into spending (date, category, amount, priority_level, payment_type, purchase_channel) "
            "values (%s, %s, %s, %s, %s, %s) ",
            (date, category, amount, priority_level, payment_type, purchase_channel)
        )

# Delete Data using only Date
def delete_data(date):
    logger.info(f"delete_spending_date called with {date}")
    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "delete from spending where date = %s", (date,)
        )

def spending_summary(start_date, end_date):
    logger.info(f"spending_summary called with start_date:{start_date}, end_date {end_date}")
    with db_cursor(commit=True) as cursor :
        cursor.execute("""select category, sum(amount) AS total_amount, round( (sum(amount) * 100.0) / sum(sum(amount)) 
                            over(), 2 ) as percentage
                            from spending
                            where date >= %s and date <= %s
                            group by category
                            order by total_amount desc""", (start_date, end_date))
        data = cursor.fetchall()
        return data

def print_data(data):
    if len(data) == 0:
        return "No Data"
    else:
        return data

if __name__ == "__main__":
    # spending = fetch_data("2025-11-15")
    # for d in print_data(spending):
    #     print(d)

    # insert_data(date="2025-11-15", category="Shopping",amount="23.23", priority_level="Need", payment_type="Credit Card", purchase_channel="Online")
    # insert_data(date="2025-11-15", category="Eduction", amount="12.56", priority_level="Want",
    #             payment_type="Debit Card", purchase_channel="Online")

    # spending = fetch_data("2025-11-15")
    # for d in print_data(spending):
    #     print(d)

    # delete_data("2025-11-15")
    spending = spending_summary("2025-02-01", "2025-02-28")
    for d in print_data(spending):
        print(d)

# uvicorn server:app --reload