import unittest

from data_agents.agents import EXAMPLES, answer
from data_agents.render_sql import render


class AgentTests(unittest.TestCase):
    def test_sales_total(self):
        result = answer('What is total sales revenue?')
        self.assertEqual(result['agent'], 'sales')
        self.assertEqual(result['rows'], [{'orders': 12, 'units_sold': 35, 'revenue': 164400.0}])

    def test_sales_by_region(self):
        result = answer('Show revenue by region')
        self.assertEqual(result['rows'][0], {'region': 'West', 'revenue': 58000.0})
        self.assertEqual(len(result['rows']), 4)

    def test_low_stock_strictly_below_threshold(self):
        result = answer('Which items are below their reorder point?')
        self.assertEqual(result['agent'], 'inventory')
        self.assertEqual({r['sku'] for r in result['rows']}, {'E101', 'H101', 'A101'})

    def test_inventory_total(self):
        result = answer('What is total inventory?')
        self.assertEqual(result['rows'], [{'skus': 7, 'stock_qty': 145}])

    def test_all_examples_and_routing(self):
        for question in EXAMPLES:
            with self.subTest(question=question):
                result = answer(question)
                self.assertTrue(result['rows'])
                self.assertIn('tool_sql', result)

    def test_unknown_question_and_wrong_agent(self):
        self.assertEqual(answer('Show revenue by region in 2025')['rows'], [])
        self.assertEqual(answer('Show revenue by region', 'inventory')['rows'], [])
        with self.assertRaises(ValueError):
            answer('')

    def test_render_sql(self):
        sql = render('demo_db', 'demo_schema', 'demo_wh')
        self.assertNotIn('__DATABASE__', sql)
        self.assertIn('CREATE AGENT DEMO_DB.DEMO_SCHEMA.PORTFOLIO_SALES_AGENT', sql)
        self.assertIn('warehouse: "DEMO_WH"', sql)
        self.assertEqual(sql.count('CREATE SEMANTIC VIEW'), 2)
        with self.assertRaises(ValueError):
            render('bad name', 'schema', 'wh')


if __name__ == '__main__':
    unittest.main()
