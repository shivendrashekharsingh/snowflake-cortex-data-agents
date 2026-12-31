# Interview walkthrough

## 60-second explanation

“I designed two retail analytics agents for sales and inventory. Each native Snowflake Cortex Agent is configured with a Cortex Analyst tool and a semantic view. The semantic views define business dimensions and metrics so questions can be translated into analytical SQL. I also built a local Python dashboard that routes six example questions to fixed SQLite tools over the same synthetic CSV data. The local demo and tests run independently. The Snowflake deployment SQL is prepared, and I would validate it in a Snowflake account before claiming a live deployment.”

## Example flow

1. Select Sales Insights and ask for revenue by region.
2. In the local demo, the router selects a fixed grouped SQL query. The result shows West at 58,000 USD.
3. In a deployed Cortex Agent, the orchestration model selects the Analyst tool, which uses the semantic view to generate and run a query.
4. For inventory, compare each SKU's stock to its reorder point. Three sample SKUs are strictly below their threshold.

## Common questions

### What makes this an agent?

The native Cortex Agents use orchestration instructions and a configured analytical tool. The local version is a deterministic simulation of routing and tool execution. It does not generate SQL with an LLM.

### Why use semantic views?

They describe the business meaning of dimensions and metrics, such as revenue and stock, and provide a consistent analytical model for Cortex Analyst.

### Why two agents?

Sales and inventory have separate data definitions and questions. A larger solution could add a routing layer to select between them or combine results with explicit business rules.

### How did you validate it?

The local unit tests cover totals, regional aggregation, threshold behavior, routing and SQL rendering. For a live deployment, run the generated SQL and check the agent's generated queries against known totals.

### What would you improve?

Add time-filtered questions, a richer evaluation set and a documented approach for ambiguous questions. Validate real data definitions and usage costs with the business team before expanding the scope.
