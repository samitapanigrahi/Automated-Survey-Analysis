import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob

try:
    df=pd.read_csv("data/survey_data.csv")
except FileNotFoundError:
    print("Error:survey_data.csv was not found in the data folder.")
    exit()

average_rating=df["rating"].mean()
department_rating=df.groupby("department")["rating"].mean()
department_count =df["department"].value_counts()

def analyze_text_sentiment(text):
    polarity = TextBlob(str(text)).sentiment.polarity
    if polarity > 0:
        return "Positive"
    elif polarity <0:
        return "Negative"
    else:
        return "Neutral"
def get_sentiment_score(text):
    return TextBlob(str(text)).sentiment.polarity

df["sentiment"] = df["response"].apply(analyze_text_sentiment)

df["sentiment_score"] = df["response"].apply(get_sentiment_score)

#print("\nSurvey Sentiment:")
#print(df[["response","sentiment","sentiment_score"]])

sentiment_count=df["sentiment"].value_counts()

#print("\nSentiment Summary:")
#print(sentiment_count)

best_department=department_rating.idxmax()
worst_department=department_rating.idxmin()

#print("\nBest Department:",best_department)
#print("Worst Department:",worst_department)

positive_count = sentiment_count.get("Positive",0)
negative_count = sentiment_count.get("Negative",0)
neutral_count= sentiment_count.get("Neutral",0)

print("\n" + "="*40)
print("SURVEY ANALYSIS REPORT")
print("="*40)

print("Total Response:",len(df))
print("Average Rating:",round(average_rating,2))
print("Best Department:",best_department)
print("Worst Department:",worst_department)

print("\nSentiment Summary")
print("Positive Responses:",positive_count)
print("Neutral Response:",neutral_count)
print("Negative Response:",negative_count)

print("="*40)

plt.figure(figsize=(6,4))

department_rating.plot(kind="bar")

plt.title("Average Rating by Department")
plt.xlabel("Department")
plt.ylabel("Average Rating")

plt.tight_layout()
plt.savefig("department_ratings.png")
plt.show()

plt.figure(figsize=(6,4))

sentiment_count.plot(kind="bar")

plt.title("Survey Sentiment Analysis")
plt.xlabel("Sentiment")
plt.ylabel("Number of Responses")

plt.tight_layout()

plt.savefig("sentiment_analysis.png")
plt.show()

plt.figure(figsize=(6,6))

sentiment_count.plot(
    kind="pie",
    autopct="%1.1f%%"
)
plt.title("Survey Sentiment Distribution")
plt.ylabel("")
plt.tight_layout()
plt.savefig("sentiment_pie_chart.png")
plt.show()

summary_df = pd.DataFrame({
    "Metric":[
        "Total Response",
        "Average Rating",
        "Best Department",
        "Worst Department",
        "Positive Responses",
        "Neutral Responses",
        "Negative Responses"
    ],
    "Value":[
        len(df),
        round(average_rating,2),
        best_department,
        worst_department,
        positive_count,
        neutral_count,
        negative_count
    ]
})
with pd.ExcelWriter("survey_summary.xlsx",engine="openpyxl") as writer:
    summary_df.to_excel(writer,sheet_name="Summary",index=False)
    df.to_excel(writer,sheet_name="Detailed Data",index=False)
print("\nExcel report saved as survey_summary.xlsx")



