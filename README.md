# Snowflake Cortex Retail Data Agents

Two focused agents for a synthetic retail analytics scenario.

| Agent | Questions | Data |
| --- | --- | --- |
| Sales Insights | Revenue by region or category, order and unit totals | 12 sample orders |
| Inventory Insights | Low-stock SKUs, stock by region, inventory totals | 7 sample SKUs |

## Architecture

```mermaid
flowchart LR
  Q[User question] --> S[Sales Cortex Agent]
  Q --> I[Inventory Cortex Agent]
  S --> A[Cortex Analyst]
  I --> B[Cortex Analyst]
  A --> V[Sales semantic view]
  B --> W[Inventory semantic view]
  V --> T[Snowflake sales table]
  W --> U[Snowflake inventory table]
```

Each native agent uses its own semantic view through a Cortex Analyst tool. The local demo provides a separate deterministic router and fixed SQLite analytical tools. It does not call a language model or Snowflake.

## Run locally

Python 3.10+ is sufficient. No packages are required.

```bash
python -m data_agents ask "Show revenue by region"
python -m data_agents ask "Which items are below their reorder point?"
python -m data_agents serve
```

Open `http://127.0.0.1:8765` for the local dashboard. Select one of the six sample questions. The result includes the SQL used. The local router accepts those examples, ignoring case and punctuation. Other questions receive a supported-question message.

```bash
python -m unittest discover -s tests -v
```

## Deploy native Cortex Agents

Use an existing dedicated Snowflake database and schema with a warehouse. Your Snowflake account must support Cortex Agents, Cortex Analyst and semantic views, and your active role must be permitted to create and use the objects. Availability and usage charges depend on your account and region. Ask your Snowflake administrator if prerequisites are missing.

1. Choose a dedicated schema with no objects named `PORTFOLIO_*` from this project. The scripts use `CREATE` and will stop if an object already exists.
2. Generate SQL with your actual unquoted identifiers.

   ```bash
   python -m data_agents.render_sql --database MY_DB --schema MY_SCHEMA --warehouse MY_WH --output deploy.sql
   ```

3. Review `deploy.sql` and run its statements in order in a Snowflake worksheet. The first section creates and populates the tables, the second creates semantic views, and the third creates the two agents. If a statement fails, review the error before continuing. Earlier statements may already have completed.
4. In Snowsight, open **AI & ML → Agents**, select the sales or inventory agent and ask the example questions. Inspect the generated SQL and compare the result with the sample data.
5. Verify the sales total is 164,400 USD and the below-threshold inventory contains E101, H101 and A101. E103 has stock equal to its threshold and is excluded.

The SQL templates follow the documented Cortex Agent and semantic-view structure. They have not been executed in a Snowflake account in this environment. The local demo and tests are independent of that deployment.

## Files

- `data/` contains the synthetic CSV data used by both the local demo and SQL generator.
- `data_agents/` contains local tools, routing, dashboard server and SQL rendering.
- `sql/` contains deployment templates for tables, semantic views and Cortex Agents.
- `web/` contains the local dashboard.
- `tests/` contains unit tests.
- `docs/interview.md` contains an interview walkthrough.
- [Hindi setup guide](docs/start-hindi.md) explains the local demo and Snowflake steps.

## References

- [Snowflake Cortex Agents quickstart](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-get-started)
- [CREATE AGENT](https://docs.snowflake.com/en/sql-reference/sql/create-agent)
- [CREATE SEMANTIC VIEW](https://docs.snowflake.com/en/sql-reference/sql/create-semantic-view)
