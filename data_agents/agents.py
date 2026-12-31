"""Deterministic local tools. The deployed Cortex agents use Snowflake instead."""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_database():
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript('''
      CREATE TABLE sales(order_id INTEGER PRIMARY KEY, order_date TEXT, region TEXT,
                         category TEXT, units INTEGER, revenue REAL);
      CREATE TABLE inventory(sku TEXT PRIMARY KEY, product TEXT, region TEXT,
                             stock_qty INTEGER, reorder_point INTEGER);
    ''')
    for table, columns in [('sales', 6), ('inventory', 5)]:
        with (ROOT / 'data' / f'{table}.csv').open(encoding='utf-8', newline='') as file:
            rows = csv.reader(file)
            next(rows)
            db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" for _ in range(columns))})', rows)
    return db


TOOLS = {
    'sales_total': ('sales', 'Totals across all sample sales records.',
        'SELECT COUNT(*) AS orders, SUM(units) AS units_sold, ROUND(SUM(revenue), 2) AS revenue FROM sales'),
    'sales_region': ('sales', 'Revenue by region, highest first.',
        'SELECT region, ROUND(SUM(revenue), 2) AS revenue FROM sales GROUP BY region ORDER BY revenue DESC, region'),
    'sales_category': ('sales', 'Revenue by category, highest first.',
        'SELECT category, ROUND(SUM(revenue), 2) AS revenue FROM sales GROUP BY category ORDER BY revenue DESC, category'),
    'stock_low': ('inventory', 'Items below their reorder point.',
        'SELECT sku, product, region, stock_qty, reorder_point FROM inventory WHERE stock_qty < reorder_point ORDER BY sku'),
    'stock_region': ('inventory', 'Current stock quantity by region.',
        'SELECT region, SUM(stock_qty) AS stock_qty FROM inventory GROUP BY region ORDER BY region'),
    'stock_total': ('inventory', 'Total SKUs and units in the sample inventory snapshot.',
        'SELECT COUNT(*) AS skus, SUM(stock_qty) AS stock_qty FROM inventory'),
}

EXAMPLES = {
    'What is total sales revenue?': 'sales_total',
    'Show revenue by region': 'sales_region',
    'Show revenue by category': 'sales_category',
    'Which items are below their reorder point?': 'stock_low',
    'Show stock by region': 'stock_region',
    'What is total inventory?': 'stock_total',
}


def normalize(text):
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', text.lower()).split())


def answer(question, agent='auto'):
    """Route supported local questions to fixed analytical tools."""
    if not question.strip() or len(question) > 500:
        raise ValueError('Enter a question of 1 to 500 characters.')
    if agent not in ('auto', 'sales', 'inventory'):
        raise ValueError('Unknown agent.')
    intent = {normalize(k): v for k, v in EXAMPLES.items()}.get(normalize(question))
    if not intent or (agent != 'auto' and TOOLS[intent][0] != agent):
        return {'agent': agent, 'answer': 'This offline demo supports the six example questions. Choose one to continue.', 'rows': []}
    agent, summary, sql = TOOLS[intent]
    with load_database() as db:
        rows = [dict(row) for row in db.execute(sql)]
    db.close()
    return {'agent': agent, 'answer': summary, 'rows': rows, 'tool_sql': sql}
