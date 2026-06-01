import requests
import pandas as pd
from sqlalchemy import create_engine, text

# 1. 先连接到 MySQL 服务本身（不指定具体数据库）
engine_server = create_engine('mysql+pymysql://root:123456@localhost:3307')
with engine_server.connect() as conn:
    # 2. 在这个连接上创建 'github' 数据库（如果它还不存在的话）
    conn.execute(text("CREATE DATABASE IF NOT EXISTS github DEFAULT CHARACTER SET utf8mb4"))
    conn.commit()  # 显式提交，确保数据库被创建

# 3. 现在连接到我们刚刚确保存在的 'github' 数据库
engine = create_engine('mysql+pymysql://root:123456@localhost:3307/github')

# 4. 从 API 获取数据、清洗、写入表
url = "https://api.github.com/repos/apache/flink/issues?state=open&per_page=30"
response = requests.get(url)
data = response.json()

records = []
for item in data:
    records.append({
        'id': item['id'],
        'title': item['title'][:100],
        'user': item['user']['login'],
        'created_at': item['created_at'],
        'comments': item['comments']
    })
df = pd.DataFrame(records)
df = df.drop_duplicates(subset=['id'])
df['title'] = df['title'].fillna('No title')

# 使用 SQLAlchemy 引擎的 connect 方法获取连接，然后传递给 to_sql
with engine.connect() as conn:
    # 注意：pandas 的 to_sql 需要 raw DBAPI connection，而不是 SQLAlchemy Connection
    # 但是直接使用 engine 本身作为 connectable 是支持的，之前的错误可能是因为版本问题
    # 尝试直接用 engine
    df.to_sql('issues', engine, if_exists='append', index=False)

print(f"成功写入 {len(df)} 条记录到 github.issues 表")