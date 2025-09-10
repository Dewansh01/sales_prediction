# This file creates a database into sql and loads the .xml files in a table in sql.

import pymysql
import pandas as pd

#== 1. Conection with my sql
conn = pymysql.connect(
    
    host = "localhost",
    user = "root",
    password = "dewansh123@B",
    autocommit= True
)
cursor = conn.cursor()

# --- 2. create s " bigmart" database ---
cursor.execute("create database if not exists bigmart")
cursor.execute("USE Bigmart")

# --- 3. Load the 3 XML files ---
df_item = pd.read_xml("df_item.xml")
df_outlet =pd.read_xml("df_outlet.xml")
df_sales =pd.read_xml("df_sales.xml")

# === 4. Create Tables Automatically ===
def create_table_from_df(df, table_name):
    cols = []
    for col in df.columns:
        dtype = df[col].dtype
        if 'int' in str(dtype):
            sql_type = 'INT'
        elif 'float' in str(dtype):
            sql_type = 'FLOAT'
        else:
            sql_type = 'VARCHAR(255)'
        cols.append(f"`{col}` {sql_type}")
    
    columns_sql = ", ".join(cols)
    create_sql = f"CREATE TABLE IF NOT EXISTS `{table_name}` ({columns_sql})"
    cursor.execute(create_sql)

# Create tables for each DataFrame
create_table_from_df(df_item, 'item_info')
create_table_from_df(df_outlet, 'outlet_info')
create_table_from_df(df_sales, 'sales_info')

# === 5. Insert Data into Tables (use executemany for speed) ===
def insert_data(df, table_name):
    df = df.where(pd.notnull(df), None)  # Replace NaN with None
    cols = ",".join([f"`{col}`" for col in df.columns])
    placeholders = ",".join(["%s"] * len(df.columns))
    insert_sql = f"INSERT INTO `{table_name}` ({cols}) VALUES ({placeholders})"
    data = [tuple(row) for row in df.itertuples(index=False, name=None)]
    cursor.executemany(insert_sql, data)


# Insert data
insert_data(df_item, 'item_info')
insert_data(df_outlet, 'outlet_info')
insert_data(df_sales, 'sales_info')

# === 6. Done ===
print("✅ BigMart database created and all tables loaded successfully!")

# Close connection
cursor.close()
conn.close()
