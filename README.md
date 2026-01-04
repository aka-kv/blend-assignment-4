# Retail Insights Assistant

A chatbot that answers business questions about Amazon sales data using Google Gemini AI.

## What This Does

This tool lets you ask natural language questions about sales data and get instant answers. For example:
- "Which region performed best?"
- "What's the total revenue?"
- "Show me top selling categories"

The chatbot reads the sales CSV, creates a summary, and uses Gemini API to answer your questions based on actual data.

## Files

- `chatbot.py` - Simple terminal-based chatbot
- `streamlit_app.py` - Web UI version with chat interface
- `requirements.txt` - Python dependencies

## How to Run

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Add your Gemini API key in the Python files (replace `your-api-key-here`)

3. Run the chatbot:
```bash
# Terminal version
python chatbot.py

# Web UI version
streamlit run streamlit_app.py
```

## Example Questions

- "What was the total revenue?"
- "Which state had the most orders?"
- "How many units were sold?"
- "What's the average order value?"
- "Show me order status breakdown"

## How It Works

The chatbot analyzes your sales CSV directly. When you ask a question, it:
1. Extracts relevant data from the CSV (e.g., if you ask about states, it groups by state)
2. Sends the actual numbers to Gemini API
3. Gemini analyzes the real data and gives insights

For example, asking "Which state performed best?" will query the CSV, calculate revenue by state, and send those numbers to Gemini for analysis. The answer is based on actual data, not a pre-made summary.

## Scalability Approach for 100GB Data

If the dataset grows to 100GB, here's how I would handle it:

**Data Processing**: Instead of loading everything into memory, I'd use Apache Spark or Dask to process data in chunks. Pre-aggregate data by time periods (daily/monthly) and dimensions (region, category) and store summaries in a database like PostgreSQL or MongoDB.

**Data Storage**: Move raw data to cloud storage like AWS S3 or Azure Blob Storage. Store processed summaries in a fast database (PostgreSQL for structured queries, or Elasticsearch for text search). Keep only recent data (last 3-6 months) in hot storage for quick access.

**Efficient Retrieval**: Use a vector database like Pinecone or Weaviate to store pre-computed insights as embeddings. When users ask questions, convert the question to a vector and retrieve the most relevant pre-computed answers. This avoids processing 100GB for every query.

**Architecture**: Set up a data pipeline that runs daily - process new data with Spark, update summary tables, refresh embeddings. The chatbot queries the summary database (fast) instead of raw data (slow). For complex queries that need raw data, use Spark jobs with caching.

**Cloud Tools**: I'd use AWS Lambda or Azure Functions for the chatbot API, S3/Blob Storage for data, Redshift or BigQuery for analytics queries, and CloudWatch/Application Insights for monitoring. Everything runs serverless to handle variable load without managing servers.

## Technical Stack

- **Python** - Main programming language
- **Google Gemini API** - Natural language understanding
- **Pandas** - Data processing
- **Streamlit** - Web interface
- **CSV** - Data storage (current scale)
