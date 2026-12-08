-- 03_score.sql
-- Parses each model's answers and joins them to the labels.
-- Decision answers a probability for 'urgent'; 0.5 is used here, other cut-offs are in 04_analysis.sql.

CREATE OR REPLACE TABLE DEMO_DB.DECISION_TEST.SCORED AS
WITH d AS (
  SELECT 'snowflake-decision' AS MODEL, TICKET_ID,
    RESP:structured_output[0]:raw_message:answers:topic:choice::STRING       AS PRED_TOPIC,
    RESP:structured_output[0]:raw_message:answers:urgent:noul::FLOAT >= 0.5  AS PRED_URGENT,
    RESP:structured_output[0]:raw_message:answers:topic:confidence::FLOAT    AS TOPIC_CONF,
    RESP:structured_output[0]:raw_message:answers:urgent:noul::FLOAT         AS URGENT_PROB,
    RESP:usage:prompt_tokens::INT AS IN_TOK, RESP:usage:completion_tokens::INT AS OUT_TOK
  FROM DEMO_DB.DECISION_TEST.RESULTS_DECISION),
g AS (
  SELECT 'llama3.1-8b' AS MODEL, TICKET_ID, RESP FROM DEMO_DB.DECISION_TEST.RESULTS_LLAMA8B
  UNION ALL
  SELECT 'claude-sonnet-4-6', TICKET_ID, RESP FROM DEMO_DB.DECISION_TEST.RESULTS_SONNET),
gp AS (
  -- General-purpose models reply with JSON text, sometimes inside code fences
  SELECT MODEL, TICKET_ID,
    TRY_PARSE_JSON(REGEXP_SUBSTR(RESP:choices[0]:messages::STRING, '\\{[^}]*\\}')) AS J,
    RESP:usage:prompt_tokens::INT AS IN_TOK, RESP:usage:completion_tokens::INT AS OUT_TOK
  FROM g),
allp AS (
  SELECT MODEL, TICKET_ID, PRED_TOPIC, PRED_URGENT, TOPIC_CONF, URGENT_PROB, IN_TOK, OUT_TOK FROM d
  UNION ALL
  SELECT MODEL, TICKET_ID, LOWER(TRIM(J:topic::STRING)), J:urgent::BOOLEAN, NULL::FLOAT, NULL::FLOAT, IN_TOK, OUT_TOK
  FROM gp)
SELECT a.MODEL, a.TICKET_ID, a.PRED_TOPIC, a.PRED_URGENT, a.TOPIC_CONF, a.URGENT_PROB, a.IN_TOK, a.OUT_TOK,
       t.TRUE_TOPIC, t.TRUE_URGENT
FROM allp a
JOIN DEMO_DB.DECISION_TEST.TICKETS t ON a.TICKET_ID = t.TICKET_ID;
