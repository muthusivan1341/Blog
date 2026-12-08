# Smarter Call Center Ticket Routing with Snowflake Decision

Code and data behind the blog post
[Smarter Call Center Ticket Routing with Snowflake Decision](https://medium.com/@muthusivan.v/smarter-call-center-ticket-routing-with-snowflake-decision-217e22f6becc).

The test sends the same two questions about 60 support tickets to three models through `AI_COMPLETE`:

- **Topic:** which team should handle the ticket (billing, technical, sales or account)?
- **Urgent:** does it need immediate action?

| Model | Type |
|---|---|
| `snowflake-decision` | Purpose-built decision model (public preview) |
| `llama3.1-8b` | Small general-purpose model |
| `claude-sonnet-4-6` | Large general-purpose model |

## Repository contents

| Path | What it contains |
|---|---|
| `sql/01_setup.sql` | Creates a scratch schema and the 60 labelled tickets |
| `sql/02_run_models.sql` | Runs the three models with `show_details => TRUE` |
| `sql/03_score.sql` | Parses the answers and joins them to the labels |
| `sql/04_analysis.sql` | Accuracy, tokens, cut-off sweep, confidence routing and credits |
| `scripts/build_decision_blog.py` | Builds figures 1–7, a figure deck and a Word draft into a `figures/` folder |
| `scripts/build_decision_flow_figure.py` | Builds figure 8 and adds it to the deck (run after the script above) |

## How to run

1. Check that cross-region inference is enabled. Snowflake Decision needs `AWS_US`, `AWS_GLOBAL` or `ANY_REGION`:
   ```sql
   SHOW PARAMETERS LIKE 'CORTEX_ENABLED_CROSS_REGION' IN ACCOUNT;
   ```
2. Replace `DEMO_DB.DECISION_TEST` in the SQL files with a database and schema you can write to.
3. Run the SQL files in order: `01` to `04`.
4. Credits appear in `SNOWFLAKE.ACCOUNT_USAGE.CORTEX_AI_FUNCTIONS_USAGE_HISTORY` after a delay. Run query 5 in `04_analysis.sql` once they are available.
5. Optional: build the figures with Python 3.9+ and the `matplotlib`, `python-docx` and `python-pptx` packages:
   ```bash
   python3 scripts/build_decision_blog.py
   python3 scripts/build_decision_flow_figure.py
   ```

One run of all three models used about 0.026 credits; the two runs in the post used about 0.05 in total.

## Notes on the results

- The tickets are synthetic and hand-labelled. With 60 tickets, each ticket is worth about 1.7 percentage points.
- The urgency cut-off and confidence thresholds were chosen on the same 60 tickets. Choose your own using your data.
- Per-million projections scale measured credits in a straight line and assume tickets of a similar length.
- Rates per token are derived from one account's usage, not published prices. See the
  [Snowflake Service Consumption Table](https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf) for pricing.
- Snowflake Decision is in public preview, so behaviour and pricing may change.

## References

- [Cortex AI Functions: Snowflake Decision](https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-decision)
- [AI_COMPLETE](https://docs.snowflake.com/en/sql-reference/functions/ai_complete)
- [CORTEX_AI_FUNCTIONS_USAGE_HISTORY view](https://docs.snowflake.com/en/sql-reference/account-usage/cortex_ai_functions_usage_history)
