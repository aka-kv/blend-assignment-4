import pandas as pd
import google.generativeai as genai

# Setup Gemini
GEMINI_API_KEY = "AIzaSyD8be_v4GM2eILOQMQWGKXA1eGoeY5lJUo"  # Replace with your actual key
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# Load CSV
def load_data():
    csv_path = r"C:\Users\Keerthivasan\Desktop\Blend\Amazon Sale Report.csv"
    df = pd.read_csv(csv_path)
    return df

# Extract relevant data based on question
def get_relevant_data(df, question):
    question_lower = question.lower()
    
    # Different queries based on keywords
    if 'state' in question_lower or 'region' in question_lower:
        data = df.groupby('ship-state').agg({
            'Amount': 'sum',
            'Order ID': 'count',
            'Qty': 'sum'
        }).sort_values('Amount', ascending=False).head(10)
        return f"Top 10 States by Revenue:\n{data.to_string()}"
    
    elif 'category' in question_lower:
        data = df.groupby('Category').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        }).sort_values('Amount', ascending=False).head(10)
        return f"Top 10 Categories:\n{data.to_string()}"
    
    elif 'status' in question_lower or 'cancelled' in question_lower or 'shipped' in question_lower:
        data = df.groupby('Status').agg({
            'Order ID': 'count',
            'Amount': 'sum'
        }).sort_values('Amount', ascending=False)
        return f"Order Status Breakdown:\n{data.to_string()}"
    
    elif 'month' in question_lower or 'time' in question_lower or 'trend' in question_lower:
        df['Month'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m')
        data = df.groupby('Month').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        }).sort_values('Month')
        return f"Monthly Sales Trend:\n{data.to_string()}"
    
    elif 'b2b' in question_lower or 'customer' in question_lower:
        data = df.groupby('B2B').agg({
            'Amount': 'sum',
            'Order ID': 'count'
        })
        return f"B2B vs B2C Breakdown:\n{data.to_string()}"
    
    # Default: overall summary
    summary = f"""
Total Revenue: ₹{df['Amount'].sum():,.2f}
Total Orders: {len(df):,}
Average Order Value: ₹{df['Amount'].mean():,.2f}
Total Units Sold: {df['Qty'].sum():,}
Unique States: {df['ship-state'].nunique()}
Date Range: {df['Date'].min()} to {df['Date'].max()}
"""
    return summary

# Ask Gemini to analyze the data
def analyze_with_gemini(question, data):
    prompt = f"""You are analyzing Amazon sales data. Here's the relevant data:

{data}

Question: {question}

Analyze this data and provide insights. Be specific with numbers. Keep response under 100 words."""
    
    response = model.generate_content(prompt)
    return response.text

def main():
    print("Loading sales data...")
    df = load_data()
    print(f"Loaded {len(df):,} records\n")
    
    print("="*60)
    print("Retail Insights Assistant")
    print("="*60)
    print("\nAsk questions like:")
    print("- Which state has highest sales?")
    print("- Show me monthly trends")
    print("- What's the order status breakdown?")
    print("- Compare B2B vs B2C sales")
    print("\nType 'exit' to quit\n")
    
    while True:
        question = input("You: ")
        
        if question.lower() in ['exit', 'quit', 'bye']:
            print("Goodbye!")
            break
        
        if not question.strip():
            continue
        
        try:
            # Get relevant data from CSV
            relevant_data = get_relevant_data(df, question)
            
            # Let Gemini analyze it
            print("\nAssistant: ", end="")
            answer = analyze_with_gemini(question, relevant_data)
            print(answer + "\n")
            
        except Exception as e:
            print(f"Error: {str(e)}\n")

if __name__ == "__main__":
    main()
