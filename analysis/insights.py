import pandas as pd
import numpy as np
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.cleaner import load_and_clean


def get_basic_stats(df):
    """Basic overview statistics."""
    return {
        "total_books": len(df["name"].unique()),
        "years_covered": f"{df['year'].min()} – {df['year'].max()}",
        "avg_rating": round(df["user_rating"].mean(), 2),
        "avg_price": round(df["price"].mean(), 2),
        "fiction_count": len(df[df["genre"] == "Fiction"]),
        "nonfiction_count": len(df[df["genre"] == "Non Fiction"]),
    }


def get_hidden_gems(df, max_reviews=5000, min_rating=4.5):
    """
    Hidden Gem Finder:
    High-rated books that haven't gotten much attention yet.
    """
    gems = df[
        (df["reviews"] <= max_reviews) &
        (df["user_rating"] >= min_rating)
    ].copy()

    gems = gems.sort_values(by=["user_rating", "reviews"], ascending=[False, True])
    gems = gems.drop_duplicates(subset="name")

    return gems[["name", "author", "user_rating", "reviews", "price", "genre"]].reset_index(drop=True)


def get_price_to_value_score(df):
    """
    Price-to-Value Score:
    Custom formula: (rating * log(reviews + 1)) / (price + 1)
    Higher score = better value for money.
    """
    df = df.copy()
    df = df.drop_duplicates(subset="name")

    df["pvt_score"] = (
        df["user_rating"] * np.log1p(df["reviews"])
    ) / (df["price"] + 1)

    df["pvt_score"] = df["pvt_score"].round(2)

    return df[["name", "author", "user_rating", "reviews", "price", "pvt_score", "genre"]] \
        .sort_values("pvt_score", ascending=False) \
        .reset_index(drop=True)


def get_genre_trend(df):
    """Genre popularity trend over the years."""
    trend = df.groupby(["year", "genre"]).size().reset_index(name="count")
    return trend


def get_top_authors(df, top_n=10):
    """Authors with the most bestselling appearances."""
    return df.groupby("author")["name"] \
        .count() \
        .reset_index(name="appearances") \
        .sort_values("appearances", ascending=False) \
        .head(top_n) \
        .reset_index(drop=True)


def get_yearly_avg_rating(df):
    """Average rating per year."""
    return df.groupby("year")["user_rating"] \
        .mean() \
        .round(2) \
        .reset_index()


if __name__ == "__main__":
    df = load_and_clean()

    print("=== BASIC STATS ===")
    stats = get_basic_stats(df)
    for k, v in stats.items():
        print(f"  {k}: {v}")

    print("\n=== HIDDEN GEMS (Top 5) ===")
    gems = get_hidden_gems(df)
    print(gems.head())

    print("\n=== PRICE-TO-VALUE TOP 5 ===")
    pvt = get_price_to_value_score(df)
    print(pvt.head())

    print("\n=== TOP AUTHORS ===")
    authors = get_top_authors(df)
    print(authors.head())