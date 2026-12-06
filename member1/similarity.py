
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class TicketSimilarity:

    def __init__(self, dataset_path="data/tickets.csv"):

        self.df = pd.read_csv(dataset_path)

        self.df["text"] = (
            self.df["title"].fillna("") + " " +
            self.df["description"].fillna("")
        )

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        self.embeddings = self.model.encode(
            self.df["text"].tolist()
        )

    def find_similar(self, ticket_text, top_k=3):

        query_embedding = self.model.encode([ticket_text])

        scores = cosine_similarity(
            query_embedding,
            self.embeddings
        )[0]

        top_indices = scores.argsort()[::-1][:top_k]

        results = []

        for index in top_indices:

            row = self.df.iloc[index]

            results.append({
                "ticket_id": row["ticket_id"],
                "title": row["title"],
                "description": row["description"],
                "category": row["category"],
                "resolution": row["resolution"],
                "similarity": round(float(scores[index]) * 100, 2)
            })

        return results
