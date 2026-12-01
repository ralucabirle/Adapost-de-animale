import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer


def recomanda_dupa_preferinte(df_animale, preferinte):
    """
    Modelul IA 1: Calculeaza compatibilitatea (%) pe baza atributelor structurate
    (specie, talie, sex, rasa, varsta_maxima, sterilizat) folosind One-Hot Encoding + Cosine Similarity.
    """
    if df_animale.empty:
        return []

    df = df_animale.copy()
    df["rasa_norm"] = df["rasa"].fillna("metis").str.lower().str.strip()
    df["sterilizat_num"] = df["sterilizat"].astype(int)

    # Construim randul virtual al preferintelor clientului
    rasa_pref = preferinte.get("rasa", "").lower().strip()
    client_row = {
        "specie": preferinte["specie"],
        "talie": preferinte["talie"],
        "sex": preferinte["sex"],
        "rasa_norm": rasa_pref if rasa_pref else "oricare",
        "varsta_ani": float(preferinte.get("varsta_max", 3)),
        "sterilizat_num": 1 if preferinte.get("sterilizat") == "da" else 0,
    }

    features_cols = ["specie", "talie", "sex", "rasa_norm", "varsta_ani", "sterilizat_num"]
    df_features = df[features_cols].copy()
    df_client = pd.DataFrame([client_row])

    # Daca clientul nu a specificat o rasa, nu penalizam rasa animalelor
    if not rasa_pref:
        df_features["rasa_norm"] = "oricare"

    combined = pd.concat([df_features, df_client], ignore_index=True)

    # Codificare One-Hot pentru variabile categoriale (cu ponderi mai mari pe specie si talie)
    encoded = pd.get_dummies(combined, columns=["specie", "talie", "sex", "rasa_norm"], dtype=float)
    for col in encoded.columns:
        if col.startswith("specie_"):
            encoded[col] *= 3.0
        elif col.startswith("talie_"):
            encoded[col] *= 2.0

    scaler = MinMaxScaler()
    encoded[["varsta_ani"]] = scaler.fit_transform(encoded[["varsta_ani"]])

    X_animale = encoded.iloc[:-1].values
    X_client = encoded.iloc[-1:].values

    similarities = cosine_similarity(X_animale, X_client).flatten()
    df["scor"] = (similarities * 100).round(2)

    rezultate = df.sort_values(by="scor", ascending=False).head(3)
    return rezultate.to_dict(orient="records")


def recomanda_dupa_descriere(df_animale, descriere_client):
    """
    Modelul IA 2 (NLP / Tendinte & Stil de viata):
    Compara textul liber scris de client cu descrierea temperamentului fiecarui animal
    folosind TF-IDF Vectorizer si Cosine Similarity.
    """
    if df_animale.empty or not descriere_client.strip():
        return []

    df = df_animale.copy()
    corpus = (
        df["specie"].fillna("") + " " +
        df["talie"].fillna("") + " " +
        df["rasa"].fillna("") + " " +
        df["descriere_temperament"].fillna("")
    ).tolist()
    corpus.append(descriere_client)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)

    similarities = cosine_similarity(tfidf_matrix[:-1], tfidf_matrix[-1:]).flatten()
    # Scalam scorul pentru afisare intuitiva intre 45% si 98% cand exista potriviri semantice
    df["scor"] = [
        round(min(98.5, max(15.0, float(s) * 180 + 35)), 2) if s > 0 else 15.0
        for s in similarities
    ]

    rezultate = df.sort_values(by="scor", ascending=False).head(3)
    return rezultate.to_dict(orient="records")