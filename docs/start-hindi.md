# Shuru kaise karein

## Local demo

1. ZIP extract karo aur project folder mein PowerShell kholo.
2. `python -m data_agents serve` run karo.
3. Browser mein `http://127.0.0.1:8765` kholo.
4. Sales ya inventory ka sample question select karo. Result ke neeche SQL bhi dekh sakte ho.
5. Demo band karne ke liye terminal mein Ctrl+C dabao.

Local demo synthetic data aur fixed SQL tools use karta hai. Isme live LLM ya Snowflake connection nahi hai.

## Snowflake mein native agents

1. Snowflake mein ek dedicated existing database, schema aur warehouse chahiye. Account mein Cortex Agents aur semantic views available hone chahiye.
2. Apne actual names ke saath command chalao.

   ```powershell
   python -m data_agents.render_sql --database MY_DB --schema MY_SCHEMA --warehouse MY_WH --output deploy.sql
   ```

3. `deploy.sql` review karke Snowsight worksheet mein order se run karo. Agar koi statement fail ho, error review karo. Pehle ke statements complete ho sakte hain.
4. Snowsight mein AI & ML → Agents kholkar Sales Insights Agent ya Inventory Insights Agent select karo.
5. `Show revenue by region` ya `Which items are below their reorder point?` poochho. Sample data ke saath result compare karo.

Native deployment is environment mein test nahi hua hai. Snowflake usage par charges lag sakte hain. Account prerequisites ke liye apne administrator se baat karo.
