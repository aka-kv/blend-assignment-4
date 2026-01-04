import pandas as pd
import google.generativeai as genai
import streamlit as st

# Page config
st.set_page_config(page_title="Sales Insights", page_icon="📊", layout="wide")

# Setup Gemini
GEMINI_API_KEY = "AIzaSyD8be_v4GM2eILOQMQWGKXA1eGoeY5lJUo"  # Replace with your actual key
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

@st.cache_data
def load_data():
    csv_path = r"C:\Users\Keerthivasan\Desktop\Blend\Amazon Sale Report.csv"
    return pd.read_csv(csv_path)

def extract_data(df, question):
    """Extract relevant data from CSV based on question"""
    question_lower = question.lower()
    
    if 'state' in question_lower or 'region' in question_lower:
        data = df.groupby('ship-state').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        }).sort_values('Amount', ascending=False).head(10)
        return data, "state"
    
    elif 'category' in question_lower:
        data = df.groupby('Category').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        }).sort_values('Amount', ascending=False).head(10)
        return data, "category"
    
    elif 'status' in question_lower:
        data = df.groupby('Status').agg({
            'Order ID': 'count',
            'Amount': 'sum'
        })
        return data, "status"
    
    elif 'month' in question_lower or 'trend' in question_lower:
        df['Month'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m')
        data = df.groupby('Month').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        }).sort_values('Month')
        return data, "monthly"
    
    elif 'b2b' in question_lower:
        data = df.groupby('B2B').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        })
        return data, "b2b"
    
    # Default summary
    summary_data = pd.DataFrame({
        'Metric': ['Total Revenue', 'Total Orders', 'Avg Order Value', 'Total Units'],
        'Value': [f"₹{df['Amount'].sum():,.2f}", f"{len(df):,}", 
                 f"₹{df['Amount'].mean():,.2f}", f"{df['Qty'].sum():,}"]
    })
    return summary_data, "summary"

def get_answer(question, df):
    """Get AI analysis of the data"""
    data, data_type = extract_data(df, question)
    
    prompt = f"""Analyze this sales data and answer the question.

Data:
{data.to_string()}

Question: {question}

Provide a concise answer with specific insights from the numbers."""
    
    response = model.generate_content(prompt)
    return response.text, data

# UI
st.title("📊 Sales Insights Assistant")
st.caption("Ask questions and get AI-powered analysis")

# Load data
df = load_data()

# Sidebar
with st.sidebar:
    st.header("Quick Stats")
    col1, col2 = st.columns(2)
    col1.metric("Orders", f"{len(df):,}")
    col2.metric("Revenue", f"₹{df['Amount'].sum()/1e6:.1f}M")
    col1.metric("States", df['ship-state'].nunique())
    col2.metric("Avg Order", f"₹{df['Amount'].mean():.0f}")
    
    st.divider()
    st.subheader("Try asking:")
    st.markdown("""
    - Which state has highest sales?
    - Show monthly trends
    - Compare B2B vs B2C
    - Top performing categories
    - Order status breakdown
    """)

# Chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "data" in msg and msg["data"] is not None:
            st.dataframe(msg["data"], use_container_width=True)

# Input
if prompt := st.chat_input("Ask about the sales data..."):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    
    # Assistant response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing data..."):
            try:
                answer, data = get_answer(prompt, df)
                st.write(answer)
                st.dataframe(data, use_container_width=True)
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer,
                    "data": data
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")
