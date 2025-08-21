import psycopg2
from psycopg2 import sql
import pandas as pd
import json

class DatabaseManager:
    """
    Manages all database interactions for the Marketing Campaign Manager application.
    """
    def __init__(self, dbname, user, password, host, port):
        self.conn_params = {
            "dbname": "Marketing Campaign Manager",
            "user": "postgres",
            "password": "123456",
            "host": host,
            "port": port
        }

    def _connect(self):
        """Establishes a connection to the PostgreSQL database."""
        try:
            conn = psycopg2.connect(**self.conn_params)
            return conn
        except psycopg2.OperationalError as e:
            print(f"Error connecting to database: {e}")
            return None

    # --- CAMPAIGN CRUD OPERATIONS ---
    def create_campaign(self, name, budget, start_date, end_date, description):
        """Creates a new marketing campaign."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO campaigns (campaign_name, budget, start_date, end_date, description)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (name, budget, start_date, end_date, description)
                )
                conn.commit()
            conn.close()

    def read_campaigns(self):
        """Reads all campaigns from the database."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM campaigns")
                columns = [desc[0] for desc in cur.description]
                campaigns = cur.fetchall()
            conn.close()
            return pd.DataFrame(campaigns, columns=columns)
        return pd.DataFrame()

    def update_campaign(self, campaign_id, name, budget, start_date, end_date, description):
        """Updates an existing campaign."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE campaigns
                    SET campaign_name = %s, budget = %s, start_date = %s, end_date = %s, description = %s
                    WHERE campaign_id = %s
                    """,
                    (name, budget, start_date, end_date, description, campaign_id)
                )
                conn.commit()
            conn.close()

    def delete_campaign(self, campaign_id):
        """Deletes a campaign and its associated channel data."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM channels WHERE campaign_id = %s", (campaign_id,))
                cur.execute("DELETE FROM campaigns WHERE campaign_id = %s", (campaign_id,))
                conn.commit()
            conn.close()

    # --- CUSTOMER CRUD OPERATIONS ---
    def create_customer(self, name, email, city, region, demographics):
        """Creates a new customer."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO customers (name, email, city, region, demographics)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (name, email, city, region, json.dumps(demographics))
                )
                conn.commit()
            conn.close()

    def read_customers(self):
        """Reads all customers from the database."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM customers")
                columns = [desc[0] for desc in cur.description]
                customers = cur.fetchall()
            conn.close()
            return pd.DataFrame(customers, columns=columns)
        return pd.DataFrame()

    def update_customer(self, customer_id, name, email, city, region, demographics):
        """Updates an existing customer."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE customers
                    SET name = %s, email = %s, city = %s, region = %s, demographics = %s
                    WHERE customer_id = %s
                    """,
                    (name, email, city, region, json.dumps(demographics), customer_id)
                )
                conn.commit()
            conn.close()

    def delete_customer(self, customer_id):
        """Deletes a customer."""
        conn = self._connect()
        if conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
                conn.commit()
            conn.close()

    # --- BUSINESS INSIGHTS ---
    def get_campaign_insights(self):
        """Provides insights into campaign performance using aggregate functions."""
        conn = self._connect()
        if not conn:
            return pd.DataFrame()

        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(campaign_id) AS total_campaigns,
                    SUM(budget) AS total_budget,
                    AVG(budget) AS average_budget,
                    MIN(budget) AS min_budget,
                    MAX(budget) AS max_budget
                FROM campaigns
            """)
            campaign_insights = cur.fetchone()

            cur.execute("""
                SELECT
                    SUM(emails_sent) AS total_emails_sent,
                    SUM(emails_opened) AS total_emails_opened,
                    SUM(emails_clicked) AS total_emails_clicked,
                    SUM(paid_ads_impressions) AS total_ad_impressions,
                    SUM(paid_ads_clicks) AS total_ad_clicks
                FROM channels
            """)
            channel_insights = cur.fetchone()

        conn.close()

        insights = {
            'Metric': [
                'Total Campaigns', 'Total Budget', 'Average Budget', 
                'Min Budget', 'Max Budget', 'Total Emails Sent',
                'Total Emails Opened', 'Total Emails Clicked', 
                'Total Ad Impressions', 'Total Ad Clicks'
            ],
            'Value': [
                campaign_insights[0], campaign_insights[1], campaign_insights[2],
                campaign_insights[3], campaign_insights[4], channel_insights[0],
                channel_insights[1], channel_insights[2], channel_insights[3],
                channel_insights[4]
            ]
        }
        return pd.DataFrame(insights)

    def get_customer_insights(self):
        """Provides insights into customer demographics."""
        conn = self._connect()
        if not conn:
            return pd.DataFrame()
        
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(customer_id) FROM customers")
            total_customers = cur.fetchone()[0]
        conn.close()
        
        insights = {
            'Metric': ['Total Customers'],
            'Value': [total_customers]
        }
        return pd.DataFrame(insights)

    def get_customer_segments(self, criteria):
        """Fetches customers based on dynamic criteria."""
        conn = self._connect()
        if not conn:
            return pd.DataFrame()

        try:
            query = "SELECT * FROM customers WHERE "
            conditions = []
            params = []
            
            if 'region' in criteria and criteria['region']:
                conditions.append("region = %s")
                params.append(criteria['region'])
            
            if 'min_purchase_months' in criteria and criteria['min_purchase_months'] is not None:
                conditions.append("last_purchase_date >= NOW() - INTERVAL '%s months'")
                params.append(criteria['min_purchase_months'])

            if not conditions:
                return self.read_customers()

            query += " AND ".join(conditions)
            
            with conn.cursor() as cur:
                cur.execute(query, params)
                columns = [desc[0] for desc in cur.description]
                customers = cur.fetchall()
            conn.close()
            
            return pd.DataFrame(customers, columns=columns)
        except Exception as e:
            print(f"Error fetching segments: {e}")
            return pd.DataFrame()