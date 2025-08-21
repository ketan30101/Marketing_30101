import streamlit as st
import pandas as pd
from datetime import date
from backend import DatabaseManager # Assumes backend.py is in the same directory

# --- CONFIGURATION ---
DB_NAME = "your_db_name"
DB_USER = "your_username"
DB_PASS = "your_password"
DB_HOST = "localhost"
DB_PORT = "5432"

db_manager = DatabaseManager(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASS,
    host=DB_HOST,
    port=DB_PORT
)

# --- UTILITY FUNCTIONS ---
def display_campaign_form(is_edit=False, selected_campaign=None):
    """Reusable form for creating and updating campaigns."""
    with st.form("campaign_form", clear_on_submit=not is_edit):
        st.subheader("Campaign Details")
        name = st.text_input("Campaign Name", value=selected_campaign['campaign_name'] if is_edit else "")
        budget = st.number_input("Budget", min_value=0.0, value=float(selected_campaign['budget']) if is_edit else 0.0)
        start_date = st.date_input("Start Date", value=pd.to_datetime(selected_campaign['start_date']) if is_edit else date.today())
        end_date = st.date_input("End Date", value=pd.to_datetime(selected_campaign['end_date']) if is_edit else date.today())
        description = st.text_area("Description", value=selected_campaign['description'] if is_edit else "")
        
        submit_button = st.form_submit_button("Update Campaign" if is_edit else "Create Campaign")
        
        if submit_button:
            if not name:
                st.error("Campaign name is required.")
                return
            
            if is_edit:
                db_manager.update_campaign(selected_campaign['campaign_id'], name, budget, start_date, end_date, description)
                st.success("Campaign updated successfully!")
            else:
                db_manager.create_campaign(name, budget, start_date, end_date, description)
                st.success("Campaign created successfully!")
            st.rerun()

def display_customer_form(is_edit=False, selected_customer=None):
    """Reusable form for creating and updating customers."""
    with st.form("customer_form", clear_on_submit=not is_edit):
        st.subheader("Customer Details")
        name = st.text_input("Name", value=selected_customer['name'] if is_edit else "")
        email = st.text_input("Email", value=selected_customer['email'] if is_edit else "")
        city = st.text_input("City", value=selected_customer['city'] if is_edit else "")
        region = st.text_input("Region", value=selected_customer['region'] if is_edit else "")
        
        submit_button = st.form_submit_button("Update Customer" if is_edit else "Create Customer")
        
        if submit_button:
            if not name or not email:
                st.error("Name and Email are required.")
                return

            if is_edit:
                db_manager.update_customer(selected_customer['customer_id'], name, email, city, region, None)
                st.success("Customer updated successfully!")
            else:
                db_manager.create_customer(name, email, city, region, None)
                st.success("Customer created successfully!")
            st.rerun()

# --- STREAMLIT APP ---
st.set_page_config(layout="wide", page_title="Marketing Campaign Manager")
st.title("📊 Marketing Campaign Manager")

st.markdown("This application helps you manage marketing campaigns, customer segments, and track performance.")

menu = [
    "Campaign Management", 
    "Customer Segmentation", 
    "Performance Tracking", 
    "Business Insights", 
    "Communication"
]
choice = st.sidebar.selectbox("Navigation", menu)

if choice == "Campaign Management":
    st.header("Campaign Management 🚀")
    
    tab1, tab2 = st.tabs(["View Campaigns", "Create/Update Campaign"])
    
    with tab1:
        st.subheader("Existing Campaigns")
        campaigns_df = db_manager.read_campaigns()
        
        if not campaigns_df.empty:
            st.dataframe(campaigns_df)
            
            st.markdown("---")
            st.subheader("Update or Delete a Campaign")
            
            campaign_list = campaigns_df['campaign_name'].tolist()
            selected_campaign_name = st.selectbox("Select a Campaign to Update/Delete", campaign_list)
            
            if selected_campaign_name:
                selected_campaign = campaigns_df[campaigns_df['campaign_name'] == selected_campaign_name].iloc[0]
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Edit Selected Campaign"):
                        st.session_state['edit_campaign'] = selected_campaign.to_dict()
                with col2:
                    if st.button("Delete Selected Campaign"):
                        db_manager.delete_campaign(selected_campaign['campaign_id'])
                        st.success("Campaign deleted successfully!")
                        st.rerun()

            if 'edit_campaign' in st.session_state and st.session_state['edit_campaign']:
                st.subheader("Edit Campaign")
                display_campaign_form(is_edit=True, selected_campaign=st.session_state['edit_campaign'])
        else:
            st.info("No campaigns found. Create one in the next tab.")
            
    with tab2:
        st.subheader("Create New Campaign")
        display_campaign_form()

elif choice == "Customer Segmentation":
    st.header("Customer Segmentation 👥")
    
    tab1, tab2, tab3 = st.tabs(["View Customers", "Create/Update Customer", "Dynamic Segments"])
    
    with tab1:
        st.subheader("Existing Customers")
        customers_df = db_manager.read_customers()
        if not customers_df.empty:
            st.dataframe(customers_df)

            st.markdown("---")
            st.subheader("Update or Delete a Customer")
            customer_list = customers_df['email'].tolist()
            selected_customer_email = st.selectbox("Select a Customer to Update/Delete", customer_list)
            
            if selected_customer_email:
                selected_customer = customers_df[customers_df['email'] == selected_customer_email].iloc[0]
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Edit Selected Customer"):
                        st.session_state['edit_customer'] = selected_customer.to_dict()
                with col2:
                    if st.button("Delete Selected Customer"):
                        db_manager.delete_customer(selected_customer['customer_id'])
                        st.success("Customer deleted successfully!")
                        st.rerun()

            if 'edit_customer' in st.session_state and st.session_state['edit_customer']:
                st.subheader("Edit Customer")
                display_customer_form(is_edit=True, selected_customer=st.session_state['edit_customer'])
        else:
            st.info("No customers found. Create one in the next tab.")

    with tab2:
        st.subheader("Create New Customer")
        display_customer_form()
    
    with tab3:
        st.subheader("Create Dynamic Segments")
        st.markdown("Define criteria to create a dynamic customer segment.")
        
        region_filter = st.text_input("Filter by Region")
        purchase_months_filter = st.number_input("Last Purchase in past X months", min_value=0)
        
        criteria = {
            'region': region_filter,
            'min_purchase_months': purchase_months_filter if purchase_months_filter > 0 else None
        }

        if st.button("Find Customers"):
            segment_df = db_manager.get_customer_segments(criteria)
            if not segment_df.empty:
                st.write(f"Found **{len(segment_df)}** customers matching the criteria:")
                st.dataframe(segment_df)
            else:
                st.info("No customers found for the specified criteria.")

elif choice == "Performance Tracking":
    st.header("Performance Tracking 📈")
    st.info("This section would show real-time dashboards based on campaign and channel data.")
    
    st.subheader("Campaign Performance Data")
    st.warning("Note: Manual data entry for demonstration purposes. In a real-world app, this would be automated.")
    
    campaigns_df = db_manager.read_campaigns()
    if not campaigns_df.empty:
        selected_campaign_id = st.selectbox(
            "Select a Campaign to update performance metrics",
            options=campaigns_df['campaign_id'],
            format_func=lambda x: campaigns_df[campaigns_df['campaign_id'] == x]['campaign_name'].iloc[0]
        )
        
        with st.form("performance_form"):
            st.subheader("Update Channel Performance")
            emails_sent = st.number_input("Emails Sent", min_value=0)
            emails_opened = st.number_input("Emails Opened", min_value=0)
            emails_clicked = st.number_input("Emails Clicked", min_value=0)
            
            submit_performance = st.form_submit_button("Update Metrics")
            if submit_performance:
                # This is a placeholder for updating the `channels` table.
                # In a full application, this would be a more complex process.
                st.success("Performance metrics updated (dummy update for now).")
    else:
        st.info("Please create campaigns first to track performance.")

elif choice == "Business Insights":
    st.header("Business Insights 🔍")
    st.markdown("Here you can find key metrics and insights derived from your campaign and customer data.")
    
    st.subheader("Campaign Insights")
    campaign_insights_df = db_manager.get_campaign_insights()
    if not campaign_insights_df.empty:
        st.table(campaign_insights_df)
    else:
        st.warning("No campaign data available for insights.")
        
    st.subheader("Customer Insights")
    customer_insights_df = db_manager.get_customer_insights()
    if not customer_insights_df.empty:
        st.table(customer_insights_df)
    else:
        st.warning("No customer data available for insights.")
        
    st.info("This section uses SQL aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) to provide high-level business intelligence.")

elif choice == "Communication":
    st.header("Communication 📧")
    st.markdown("Schedule and send marketing emails to your customer segments.")
    
    with st.form("email_form"):
        st.subheader("Schedule Email Campaign")
        
        campaigns_df = db_manager.read_campaigns()
        if not campaigns_df.empty:
            campaign_names = campaigns_df['campaign_name'].tolist()
            selected_campaign = st.selectbox("Select a Campaign", options=campaign_names)
            
            st.markdown("---")
            st.subheader("Target Audience")
            region_filter = st.text_input("Target Region (optional)")
            purchase_months_filter = st.number_input("Last Purchase in past X months (optional)", min_value=0)
            
            st.markdown("---")
            st.subheader("Email Content")
            email_subject = st.text_input("Email Subject")
            email_body = st.text_area("Email Body")
            
            send_button = st.form_submit_button("Schedule Email")
            
            if send_button:
                if not email_subject or not email_body:
                    st.error("Email subject and body are required.")
                else:
                    criteria = {
                        'region': region_filter,
                        'min_purchase_months': purchase_months_filter if purchase_months_filter > 0 else None
                    }
                    target_customers_df = db_manager.get_customer_segments(criteria)
                    
                    if not target_customers_df.empty:
                        st.success(f"Successfully scheduled email '{email_subject}' for {len(target_customers_df)} customers.")
                        st.dataframe(target_customers_df[['name', 'email']])
                        # Here you would integrate with an email sending service
                    else:
                        st.warning("No customers found for the specified targeting criteria. Email not sent.")
        else:
            st.info("Please create a campaign and customers before scheduling an email.")