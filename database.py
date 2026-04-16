import pymysql

def get_connection():
    return pymysql.connect(
        host='resume-db-new.cvam68u0i3fo.eu-north-1.rds.amazonaws.com',
        user='admin',
        password='Admin1234',
        database='resume_db',
        port=3306
    )

if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Connected to RDS successfully!")
        conn.close()
    except Exception as e:
        print("Error:", e)