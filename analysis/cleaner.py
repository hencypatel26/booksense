import pandas as pd

def load_and_clean(filepath="data/bestsellers.csv"):
    df = pd.read_csv(filepath)

    # Rename columns for easier access
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    # Drop duplicates
    df = df.drop_duplicates()

    # Ensure correct data types
    df["year"] = df["year"].astype(int)
    df["price"] = df["price"].astype(float)
    df["user_rating"] = df["user_rating"].astype(float)
    df["reviews"] = df["reviews"].astype(int)

    # Strip whitespace from text columns
    df["name"] = df["name"].str.strip()
    df["author"] = df["author"].str.strip()
    df["genre"] = df["genre"].str.strip()

    return df


if __name__ == "__main__":
    df = load_and_clean()
    print("✅ Data loaded successfully!")
    print(f"Shape: {df.shape}")
    print(df.head())
    print("\nColumns:", df.columns.tolist())