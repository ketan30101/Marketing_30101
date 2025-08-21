CREATE TABLE campaigns (
    campaign_id SERIAL PRIMARY KEY,
    campaign_name VARCHAR(255) NOT NULL,
    budget DECIMAL(10, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    description TEXT
);

CREATE TABLE channels (
    channel_id SERIAL PRIMARY KEY,
    campaign_id INT REFERENCES campaigns(campaign_id),
    channel_name VARCHAR(50) NOT NULL,
    emails_sent INT DEFAULT 0,
    emails_opened INT DEFAULT 0,
    emails_clicked INT DEFAULT 0,
    paid_ads_impressions INT DEFAULT 0,
    paid_ads_clicks INT DEFAULT 0
);

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    city VARCHAR(100),
    region VARCHAR(100),
    demographics JSONB,
    last_purchase_date DATE
);

CREATE TABLE segments (
    segment_id SERIAL PRIMARY KEY,
    segment_name VARCHAR(255) NOT NULL,
    criteria JSONB
);

CREATE TABLE campaign_customer (
    campaign_id INT REFERENCES campaigns(campaign_id),
    customer_id INT REFERENCES customers(customer_id),
    PRIMARY KEY (campaign_id, customer_id)
);