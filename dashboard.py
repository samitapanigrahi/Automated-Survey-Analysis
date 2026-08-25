import io
import streamlit as st
import pandas as pd
from textblob import TextBlob
import matplotlib.pyplot as plt

# Page Configuration
st.set_page_config(
    page_title="Survey Analysis Dashboard",
    page_icon= "📊",
    layout="centered"
)

# Custom CSS Styling
st.markdown("""
<style>
/* Change main background to Pure White */
.stApp, [data-testid="stAppViewContainer"] {
    background-color: #e6f4f1 !important;
}
.header-container{
    background-color: #4f46e5;
    padding : 24px;
    border-radius: 12px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.05)
}
.header-container h1{
    color:white;
    margin:0;
    font-size: 28px;
}
.header-container p{
    margin: 5px 0 0 0;
    font-size:14px;
    opacity:0.9;
}
/*Section  Titles*/
.section{
    color: #312e81;
    font-size: 20px;
    font-weight: 700;
    margin-top: 30px;
    margin-bottom: 12px;
}
/*Metric Card Customization */
[data-testid="stMetric"]{
    background-color:#ffffff;
    padding: 15px;
    border-radius: 10px;
    box-shadow: 0px 2px 6px rgba(0,0,0,0.04);
    border: 1px solid #d1e5e1;
}
/* Fix large metric text size */
[data-testid="stMetricValue"] {
    font-size: 22px !important;
    font-weight:bold;
    color: #1e1b4b;
}
[data-testid="stMetricLabel"] {
    font-size: 14px !important;
    color: #4b5563;
}
/*Sentiment Badge Colors */
.sentiment-positive{
    color: #16a34a;
    font-weight: bold;
}
.sentiment-neutral{
    color: #d97706;
    font-weight:bold;
}
.sentiment-negative{
    color: #dc2626;
    font-weight: bold;
}
/* Dashboard Footer */
.footer{
    text-align: center;
    padding: 20px;
    margin-top: 50px;
    font-size: 12px;
    color: #6b7280;
    border-top: 1px solid #cbd5e1;
}
</style>
""", unsafe_allow_html= True)

# Company Logo and Branding Header
col_logo, col_title = st.columns([1,4])

# Company Logo Placeholder
with col_logo:
    st.image(
        "https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=80
    )
with col_title:
    st.markdown(
        '<div class="header-container"><h1>📊 Automated Survey Analysis Dashboard</h1></div>',
    unsafe_allow_html= True
)

# File Uploader
uploaded_file= st.file_uploader(
    "📁 Upload your survey CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.success("✅ Survey file uploaded successfully!")

    # Standardize headers to lowercase & strip whitespace
    df.columns = df.columns.str.strip().str.lower()

    # Smart mapping for common real-world CSV column names
    column_mapping = {
        'score': 'rating',
        'stars': 'rating',
        'value': 'rating',
        'category': 'department',
        'dept': 'department',
        'section': 'department',
        'feedback': 'response',
        'comments': 'response',
        'comment': 'response',
        'review': 'response',
        'text': 'response'
    }
    df = df.rename(columns=column_mapping)

    # Fallback placeholders if a column is missing entirely
    if 'rating' not in df.columns:
        df['rating'] = 3.0
    if 'department' not in df.columns:
        df['department'] = 'General'
    if 'response' not in df.columns:
        df['response'] = 'No text provided'
    
    # Sentiment Analysis Calculations
    def analyze_text_sentiment(text):
        polarity = TextBlob(str(text)).sentiment.polarity

        if polarity > 0:
            return "Positive"
        elif polarity < 0:
            return "Negative"
        else:
            return "Neutral"
        
    def get_sentiment_score(text):
        return TextBlob(str(text)).sentiment.polarity
    
    df["sentiment"] = df["response"].apply(analyze_text_sentiment)
    df["sentiment_score"] = df["response"].apply(get_sentiment_score)

    #-----------------------------------------------------------------
    # NEW : SIDEBAR DEPARTMENT FILTER
    #-----------------------------------------------------------------
    st.sidebar.markdown("## 📂 Filters")

    # Get list of unique departments dynamically
    available_depts = ["All"] + sorted(list(df["department"].unique()))
    selected_dept = st.sidebar.selectbox(
        "Filter by Department",options=available_depts,index=0
    )

    # Sentiment Filter
    sentiment_options = ["All","Positive","Neutral","Negative"]
    selected_sentiment = st.sidebar.selectbox(
        "Filter by Sentiment",options=sentiment_options,index=0
    )
    # Create a filtered dataframe based on user choice

    df_filtered=df.copy()

    if selected_dept !="All":
        df_filtered=df_filtered[df_filtered["department"]==selected_dept]

    if selected_sentiment != "All":
        df_filtered=df_filtered[df_filtered["sentiment"]==selected_sentiment]

    #--------------------------------------------------------------------
    
    #Core Metrics on Filterd Data
    average_rating = df_filtered["rating"].mean()
    overall_dept_rating = df.groupby("department")["rating"].mean()
    sentiment_count = df_filtered["sentiment"].value_counts()

    best_department = (
      overall_dept_rating.idxmax() if not overall_dept_rating.empty else "N/A"
    )
    worst_department = (
      overall_dept_rating.idxmin() if not overall_dept_rating.empty else "N/A"
    )

    # Executive Summary
    st.markdown(
        '<div class="section"> 📋 Survey Summary</div>',
        unsafe_allow_html= True
    )

    col1,col2,col3,col4 = st.columns(4)

    col1.metric("Total Responses",
                len(df_filtered)
    )
    col2.metric("⭐Average Rating",
                round(average_rating,2)
    )
    col3.metric("🏆Best Department",
                best_department
    )
    col4.metric("⚠️Worst Department",
                worst_department
    )

    st.markdown(
        '<div class = "section">😊 Sentiment Summary</div>',
        unsafe_allow_html= True
    ) 
    col1, col2, col3 = st.columns(3)
    col1.metric(
        "😊 Positive",
        sentiment_count.get("Positive",0)
    )
    col2.metric(
        "🙂 Neutral",
        sentiment_count.get("Neutral",0)
    )
    col3.metric(
        "😞 Negative",
        sentiment_count.get("Negative",0)
    )
    st.markdown(
        '<div class = "section">📈 Average Rating by Department</div>',
        unsafe_allow_html= True
    )
    chart_dept_rating=df_filtered.groupby("department")["rating"].mean()
    fig_dept, ax_dept = plt.subplots(figsize=(6, 3))
    ax_dept.bar(
        chart_dept_rating.index, 
        chart_dept_rating.values, 
        color="#4f46e5",
        width=0.4,
        )
    ax_dept.tick_params(axis='x',labelsize=8)
    ax_dept.set_ylim(0, 5)
    ax_dept.set_yticks([0, 1, 2, 3, 4, 5])
    ax_dept.set_ylabel("Rating")
    st.pyplot(fig_dept)

    # Department-wise Sentiment Analysis
    st.markdown(
        '<div class="section">🏢 Department-wise Sentiment Analysis</div>',
        unsafe_allow_html=True
    )

    dept_sentiment=pd.crosstab(
        df_filtered["department"],
        df_filtered["sentiment"]
    )

    st.dataframe(
        dept_sentiment,
        use_container_width=True
    )

    fig_dept_sent,ax_dept_sent= plt.subplots(figsize=(6,3))

    dept_sentiment.plot(
        kind="bar",
        stacked=True,
        ax=ax_dept_sent,
        width=0.5
    )

    ax_dept_sent.set_xlabel("Department")
    ax_dept_sent.set_ylabel("Number of Responses")
    ax_dept_sent.tick_params(axis="x",labelsize=8)
    ax_dept_sent.legend(title="Sentiment")

    plt.xticks(rotation=0)
    plt.tight_layout()

    st.pyplot(fig_dept_sent)

    # Sentiment Distribution Bar Chart
    st.markdown(
        '<div class = "section">📊 Sentiment Distribution</div>',
        unsafe_allow_html=True
    )
    fig_sent, ax_sent = plt.subplots(figsize=(6, 3))
    ax_sent.bar(
        sentiment_count.index,
        sentiment_count.values,
        color="#4f46e5",
        width=0.4,
    )
    ax_sent.tick_params(axis='x',labelsize=8)
    ax_sent.set_ylabel("Number of Responses")
    ax_sent.set_xlabel("Sentiment")
    st.pyplot(fig_sent)

    #Pie Chart
    st.markdown(
        '<div class = "section">🥧 Sentiment Distribution Pie Chart</div>',
        unsafe_allow_html=True
    )
    fig,ax = plt.subplots(figsize=(5,5))
    ax.pie(
        sentiment_count,
        labels= sentiment_count.index,
        autopct = "%1.1f%%"
    )
    ax.set_title("Survey Sentiment Distribution")

    st.pyplot(fig)

    # Data table
    st.markdown(
        '<div class = "section">📝 Survey Sentiment Analysis</div>',
        unsafe_allow_html=True
    )
    st.dataframe(
        df[
            ["response",
            "sentiment",
            "sentiment_score"
            ]
        ],
        use_container_width= True
    ) 

    #Excel Report
    st.markdown(
        '<div class = "section">📥 Download Excel Report</div>',
        unsafe_allow_html=True
    )
    #Create Excel file in memory

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer,engine = "openpyxl") as writer:
        #Sheet 1: Analyzed Data
        df.to_excel(writer,sheet_name="Survey_Analysis",index=False)
        # Sheet 2: Department Summary
        dept_summary = df.groupby("department")["rating"].agg(
            ["count","mean"]
        )
        dept_summary.columns=["Total Responses","Average Rating"]
        dept_summary.to_excel(writer,sheet_name="Department_Summary")
    buffer.seek(0)
    st.download_button(
        label = "📥 Download Survey Report",
        data=buffer,
        file_name="survey_summary.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    #Dashboard Footer
    st.markdown(
        '<div class ="footer">Automated Survey Analytics Platform . Built with Streamlit and TextBlob NLP . Project Version 1.0</div>',
        unsafe_allow_html=True
    )
        

        