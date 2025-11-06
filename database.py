from sqlalchemy import text, create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from pymysql.constants import CLIENT
import os

load_dotenv()

db_url = f'mysql+pymysql://{os.getenv('dbuser')}:{os.getenv('dbpassword')}@{os.getenv('dbhost')}:{os.getenv('dbport')}/{os.getenv('dbname')}'

engine= create_engine(
    db_url,
    connect_args= {"client_flag" : CLIENT.MULTI_STATEMENTS}
)

session = sessionmaker(bind=engine)
db = session()

create_table = text("""
    CREATE TABLE IF NOT EXISTS users(
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR (150) NOT NULL,
        email VARCHAR (150) NOT NULL,
        password VARCHAR (255) NOT NULL
    );
                    
    CREATE TABLE IF NOT EXISTS expense(
        id INT AUTO_INCREMENT PRIMARY KEY,
        description VARCHAR(255) NOT NULL,
        amount INT NOT NULL,
        userId INT NOT NULL,
        FOREIGN KEY (userId) REFERENCES users(id)    
    );
""")


db.execute(create_table)

print("Successfully created the table")