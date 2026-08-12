import sqlite3
import pandas as pd
conn = sqlite3.connect("transactions.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT,
        amount REAL,
        date TEXT,
        card TEXT
    )
""")
conn.commit()
cursor.execute("SELECT COUNT(*) FROM transactions")
count = cursor.fetchone()[0]
if count == 0:
    print("Таблица")
    test_data = [
        ("покупка", 15000, "2025-03-01", "8600****1234"),
        ("покупка", 8500,  "2025-03-01", "8600****5678"),
        ("снятие",  50000, "2025-03-02", "8600****1234"),
        ("покупка", 12000, "2025-03-02", "8600****9999"),
        ("перевод", 30000, "2025-03-03", "8600****5678"),
        ("покупка", 4500,  "2025-03-03", "8600****1234"),
        ("снятие",  20000, "2025-03-04", "8600****9999"),
        ("покупка", 9800,  "2025-03-04", "8600****5678"),
        ("покупка", 22000, "2025-03-05", "8600****1234"),
        ("перевод", 15000, "2025-03-05", "8600****9999"),
    ]
    cursor.executemany(
        "INSERT INTO transactions (type, amount, date, card) VALUES (?, ?, ?, ?)",
        test_data
    )
    conn.commit()
    print(f"Добавлено {len(test_data)} записей\n")
df = pd.read_sql("SELECT * FROM transactions", conn)
df["date"] = pd.to_datetime(df["date"]).dt.date
print(f"Всего транзакций: {len(df)}")
print("\n Суммы и количество по типам операций ")
by_type = df.groupby("type").agg(
    количество=("amount", "count"),
    сумма=("amount", "sum")
).reset_index()
print(by_type.to_string(index=False))
print("\n Обороты по дням")
by_day = (
    df.groupby("date")["amount"]
    .sum()
    .reset_index(name="оборот")
    .sort_values("date")
)
print(by_day.to_string(index=False))
print("\nТоп-10 карт по обороту")
by_card = (
    df.groupby("card")["amount"]
    .sum()
    .reset_index(name="оборот")
    .sort_values("оборот", ascending=False)
    .head(10)
)
print(by_card.to_string(index=False))
print("Сравнение с SQL")
print("\nсуммы и количество по типам")
sql_type = pd.read_sql("""
    SELECT type,
           COUNT(*) as количество,
           SUM(amount) as сумма
    FROM transactions
    GROUP BY type
""", conn)
print(sql_type.to_string(index=False))
print("\nобороты по дням")
sql_day = pd.read_sql("""
    SELECT date,
           SUM(amount) as оборот
    FROM transactions
    GROUP BY date
    ORDER BY date
""", conn)
print(sql_day.to_string(index=False))
print("\ттоп-10 карт")
sql_card = pd.read_sql("""
    SELECT card,
           SUM(amount) as оборот
    FROM transactions
    GROUP BY card
    ORDER BY оборот DESC
    LIMIT 10
""", conn)
print(sql_card.to_string(index=False))
print("Сравнение ключевых цифр (pandas vs sql)")
pandas_total = df["amount"].sum()
sql_total = pd.read_sql("SELECT SUM(amount) as total FROM transactions", conn).iloc[0, 0]
print(f"Общая сумма:          pandas = {pandas_total:>12,.0f}    SQL = {sql_total:>12,.0f}  → {'OK' if pandas_total == sql_total else 'РАЗНИЦА!'}")
pandas_count = len(df)
sql_count = pd.read_sql("SELECT COUNT(*) as cnt FROM transactions", conn).iloc[0, 0]
print(f"Количество:           pandas = {pandas_count:>12}    SQL = {sql_count:>12}  → {'OK' if pandas_count == sql_count else 'РАЗНИЦА!'}")
pandas_max = by_card["оборот"].iloc[0]
sql_max = sql_card["оборот"].iloc[0]
print(f"Макс. оборот карты:   pandas = {pandas_max:>12,.0f}    SQL = {sql_max:>12,.0f}  → {'OK' if pandas_max == sql_max else 'РАЗНИЦА!'}")
conn.close()
print("\nГотово.")