-- 01_setup.sql
-- Creates a scratch schema and 60 hand-labelled support tickets
-- (15 per topic: billing, technical, sales, account; 9 marked urgent).
-- Change DEMO_DB.DECISION_TEST to any database and schema you can write to.

-- Snowflake Decision requires cross-region inference (AWS_US, AWS_GLOBAL or ANY_REGION):
-- SHOW PARAMETERS LIKE 'CORTEX_ENABLED_CROSS_REGION' IN ACCOUNT;

CREATE SCHEMA IF NOT EXISTS DEMO_DB.DECISION_TEST
  COMMENT = 'Scratch schema: Snowflake Decision vs general-purpose model test';

CREATE OR REPLACE TABLE DEMO_DB.DECISION_TEST.TICKETS (
  TICKET_ID INT, TICKET_TEXT VARCHAR, TRUE_TOPIC VARCHAR, TRUE_URGENT BOOLEAN) AS
SELECT * FROM VALUES
(1,'I was charged twice for my subscription this month. Please refund the duplicate payment.','billing',FALSE),
(2,'Our invoice shows 50 seats but we only have 35 users. Can you correct it before we pay?','billing',FALSE),
(3,'Your payment page keeps rejecting our corporate card and our service will be suspended tomorrow.','billing',TRUE),
(4,'Where can I download last quarter''s invoices for our auditors?','billing',FALSE),
(5,'We were billed in USD but our contract says EUR. Please reissue the invoice.','billing',FALSE),
(6,'The renewal charge was much higher than last year with no notice. I need an explanation.','billing',FALSE),
(7,'Please update the billing address on our account to our new Berlin office.','billing',FALSE),
(8,'Our account was suspended for non-payment but we paid last week. Production is down, fix this now.','billing',TRUE),
(9,'Can we switch from monthly to annual billing and get the discount applied to this cycle?','billing',FALSE),
(10,'The VAT number is missing on our invoices, so finance cannot process them.','billing',FALSE),
(11,'I cancelled last month but was still charged. I want a refund.','billing',FALSE),
(12,'Credit note promised by your team has not arrived after three weeks.','billing',FALSE),
(13,'Why does my invoice include a usage overage fee I do not recognise?','billing',FALSE),
(14,'Payment failed and we get a banner saying access ends today. Urgent help please.','billing',TRUE),
(15,'Can you split the invoice across two cost centres?','billing',FALSE),
(16,'The dashboard has been returning 500 errors for all users since this morning.','technical',TRUE),
(17,'The Salesforce integration stopped syncing contacts after your last update.','technical',FALSE),
(18,'Our nightly data export job fails with a timeout error every night this week.','technical',FALSE),
(19,'Single sign-on is broken and nobody in the company can log in. Critical outage.','technical',TRUE),
(20,'The mobile app crashes when I open the reports tab on Android 15.','technical',FALSE),
(21,'API calls return 429 rate limit errors even though we are under our quota.','technical',FALSE),
(22,'Charts are rendering blank in Safari but work fine in Chrome.','technical',FALSE),
(23,'Webhook notifications are arriving hours late, which breaks our order workflow.','technical',FALSE),
(24,'Customer data is visible to the wrong tenant. This looks like a security incident.','technical',TRUE),
(25,'The CSV import rejects files with UTF-8 accented characters.','technical',FALSE),
(26,'After enabling two-factor authentication I cannot receive the SMS code.','technical',FALSE),
(27,'Search results are very slow, taking over 30 seconds for simple queries.','technical',FALSE),
(28,'Our payments API integration is returning invalid signature errors since yesterday.','technical',FALSE),
(29,'Everything is down for our EU users right now and we are losing orders every minute.','technical',TRUE),
(30,'The scheduled report emails are no longer being delivered.','technical',FALSE),
(31,'What is the price difference between the Team and Enterprise plans?','sales',FALSE),
(32,'We want to add 200 seats next quarter. Can we get volume pricing?','sales',FALSE),
(33,'Do you offer a discount for non-profit organisations?','sales',FALSE),
(34,'We are evaluating vendors and need a quote by Friday for our board meeting.','sales',FALSE),
(35,'Can I get a demo of the analytics add-on for my leadership team?','sales',FALSE),
(36,'Is there a free trial of the Enterprise plan before we commit?','sales',FALSE),
(37,'We are considering upgrading to Premium. What extra features would we get?','sales',FALSE),
(38,'Our procurement team needs a formal proposal and your security questionnaire answers.','sales',FALSE),
(39,'Do you have a reseller or partner programme in Australia?','sales',FALSE),
(40,'What would multi-year pricing look like for a three-year commitment?','sales',FALSE),
(41,'Can we bundle the data connector and the reporting module at a lower price?','sales',FALSE),
(42,'I would like to talk to someone about expanding to our Asia offices.','sales',FALSE),
(43,'Does the Starter plan include API access, or do we need to upgrade?','sales',FALSE),
(44,'We have a competing offer and need your best price today to make a decision.','sales',FALSE),
(45,'Please send me your pricing sheet and case studies for the retail sector.','sales',FALSE),
(46,'Please add my colleague Priya as an administrator on our workspace.','account',FALSE),
(47,'I need to change the email address on my login.','account',FALSE),
(48,'Our administrator left the company and nobody can manage users. How do we regain admin access?','account',TRUE),
(49,'How do I delete my account and all personal data under GDPR?','account',FALSE),
(50,'Please transfer workspace ownership from John to me.','account',FALSE),
(51,'I think someone else logged into my account from another country. Please lock it.','account',TRUE),
(52,'Can we merge our two workspaces into one organisation?','account',FALSE),
(53,'I forgot which email I used to sign up. Can you help me find my account?','account',FALSE),
(54,'Remove former employees from our team list, they should no longer have access.','account',FALSE),
(55,'How do I rename our organisation in the app?','account',FALSE),
(56,'Please reactivate a user we deactivated by mistake.','account',FALSE),
(57,'Change the default timezone for all users in our workspace to IST.','account',FALSE),
(58,'I need a list of everyone who has access to our account for an audit.','account',FALSE),
(59,'Can I set up a second workspace for our test environment under the same account?','account',FALSE),
(60,'Update my display name and profile photo, the settings page will not let me.','account',FALSE)
AS t(TICKET_ID, TICKET_TEXT, TRUE_TOPIC, TRUE_URGENT);
