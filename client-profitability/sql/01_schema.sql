DROP SCHEMA IF EXISTS cib CASCADE;
CREATE SCHEMA cib;
SET search_path = cib;

CREATE TABLE clients (
  client_id varchar(8) PRIMARY KEY, client_name text NOT NULL, industry text NOT NULL,
  country text NOT NULL, region text NOT NULL,
  company_size text NOT NULL CHECK (company_size IN ('Small','Mid','Large')),
  onboarding_date date NOT NULL, relationship_manager text NOT NULL, credit_rating text NOT NULL);
CREATE TABLE accounts (
  account_id varchar(8) PRIMARY KEY, client_id varchar(8) NOT NULL REFERENCES clients,
  account_type text NOT NULL, currency char(3) NOT NULL, open_date date, status text NOT NULL,
  avg_balance_usd numeric(16,2) NOT NULL CHECK (avg_balance_usd >= 0));
CREATE TABLE transactions (
  transaction_id varchar(10) PRIMARY KEY, account_id varchar(8) NOT NULL REFERENCES accounts,
  txn_date date NOT NULL, txn_type text NOT NULL,
  amount_usd numeric(16,2) NOT NULL CHECK (amount_usd > 0), channel text NOT NULL,
  status text NOT NULL CHECK (status IN ('Completed','Failed','Reversed')), fee_usd numeric(12,2) NOT NULL);
CREATE TABLE revenue (
  client_id varchar(8) REFERENCES clients, revenue_month date, revenue_type text,
  revenue_usd numeric(16,2) NOT NULL CHECK (revenue_usd >= 0),
  PRIMARY KEY (client_id, revenue_month, revenue_type));
CREATE TABLE service_costs (
  client_id varchar(8) REFERENCES clients, cost_month date, cost_type text,
  cost_usd numeric(16,2) NOT NULL CHECK (cost_usd >= 0),
  PRIMARY KEY (client_id, cost_month, cost_type));

CREATE INDEX ix_acc_client ON accounts(client_id);
CREATE INDEX ix_txn_acc_date ON transactions(account_id, txn_date);
