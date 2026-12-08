-- 02_run_models.sql
-- Sends the same two questions (topic and urgency) to three models through AI_COMPLETE.
-- show_details => TRUE returns token counts with each answer.
-- Run each statement twice (for example, into *_R2 tables) to check that results repeat.

-- Snowflake Decision: structured answers with probabilities
CREATE OR REPLACE TABLE DEMO_DB.DECISION_TEST.RESULTS_DECISION AS
SELECT TICKET_ID,
  AI_COMPLETE(model => 'snowflake-decision', prompt => TO_JSON({
    'state': TICKET_TEXT,
    'questions': {
      'topic': {'type': 'choice', 'instructions': 'Which team should handle this support ticket?',
        'criteria': {'billing':   'Charges, invoices, payments, refunds, billing details',
                     'technical': 'Bugs, errors, outages, integrations, performance, security incidents',
                     'sales':     'Pricing, quotes, plans, upgrades, demos, new purchases',
                     'account':   'Users, logins, admin rights, ownership, profile and workspace settings'}},
      'urgent': {'type': 'noul', 'instructions': 'The ticket needs immediate action because service is down, access is about to be lost, or there is a security risk'}}}),
    show_details => TRUE) AS RESP
FROM DEMO_DB.DECISION_TEST.TICKETS;

-- Small general-purpose model: same criteria, JSON reply
CREATE OR REPLACE TABLE DEMO_DB.DECISION_TEST.RESULTS_LLAMA8B AS
SELECT TICKET_ID,
  AI_COMPLETE(model => 'llama3.1-8b', prompt =>
    'Classify the support ticket. Topic must be exactly one of: billing (charges, invoices, payments, refunds, billing details), technical (bugs, errors, outages, integrations, performance, security incidents), sales (pricing, quotes, plans, upgrades, demos, new purchases), account (users, logins, admin rights, ownership, profile and workspace settings). Urgent is true only if the ticket needs immediate action because service is down, access is about to be lost, or there is a security risk. Reply with JSON only, in the form {"topic": "...", "urgent": true|false}.\nTicket: ' || TICKET_TEXT,
    show_details => TRUE) AS RESP
FROM DEMO_DB.DECISION_TEST.TICKETS;

-- Large general-purpose model: same prompt
CREATE OR REPLACE TABLE DEMO_DB.DECISION_TEST.RESULTS_SONNET AS
SELECT TICKET_ID,
  AI_COMPLETE(model => 'claude-sonnet-4-6', prompt =>
    'Classify the support ticket. Topic must be exactly one of: billing (charges, invoices, payments, refunds, billing details), technical (bugs, errors, outages, integrations, performance, security incidents), sales (pricing, quotes, plans, upgrades, demos, new purchases), account (users, logins, admin rights, ownership, profile and workspace settings). Urgent is true only if the ticket needs immediate action because service is down, access is about to be lost, or there is a security risk. Reply with JSON only, in the form {"topic": "...", "urgent": true|false}.\nTicket: ' || TICKET_TEXT,
    show_details => TRUE) AS RESP
FROM DEMO_DB.DECISION_TEST.TICKETS;
