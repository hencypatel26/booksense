import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_ai_summary(df, subgenre_counts, top_authors, hidden_gems, pvt_top):
    prompt = f"""
You are a book market analyst. Analyze this Amazon Bestsellers data (2009-2019) and give sharp, specific insights.

DATASET OVERVIEW:
- Total unique books: {df['name'].nunique()}
- Average rating: {round(df['user_rating'].mean(), 2)}
- Average price: ${round(df['price'].mean(), 2)}
- Fiction books: {len(df[df['genre']=='Fiction'])}
- Non-Fiction books: {len(df[df['genre']=='Non Fiction'])}

TOP SUB-GENRES BY COUNT:
{subgenre_counts.head(5).to_string(index=False)}

TOP 5 AUTHORS:
{top_authors.head(5).to_string(index=False)}

TOP 3 HIDDEN GEMS:
{hidden_gems.head(3)[['name','author','user_rating','reviews']].to_string(index=False)}

TOP 3 PRICE-TO-VALUE BOOKS:
{pvt_top.head(3)[['name','author','pvt_score']].to_string(index=False)}

Write exactly 5 insights in this format:
1. [INSIGHT TITLE]: One sharp, specific sentence about what the data reveals.
2. [INSIGHT TITLE]: One sharp, specific sentence.
3. [INSIGHT TITLE]: One sharp, specific sentence.
4. [INSIGHT TITLE]: One sharp, specific sentence.
5. [INSIGHT TITLE]: One sharp, specific sentence.

Then write a 2-sentence CONCLUSION summarizing the biggest opportunity.
Be specific with numbers. No fluff.
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=600
    )
    return response.choices[0].message.content


def generate_book_recommendation(genre, min_rating, max_price, df):
    filtered = df[
        (df['genre'] == genre) &
        (df['user_rating'] >= min_rating) &
        (df['price'] <= max_price)
    ].drop_duplicates(subset='name').sort_values('user_rating', ascending=False).head(10)

    if filtered.empty:
        return "No books found with these filters. Try adjusting your preferences."

    book_list = filtered[['name','author','user_rating','price']].to_string(index=False)

    prompt = f"""
You are a friendly book recommendation expert.

A reader wants a {genre} book with rating >= {min_rating} and price <= ${max_price}.

Available options:
{book_list}

Pick the BEST 3 books and explain in 1-2 sentences why each is worth reading.
Format:
📖 BOOK TITLE by Author
Why: [reason]

Be warm, specific, and enthusiastic.
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        max_tokens=400
    )
    return response.choices[0].message.content