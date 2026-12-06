
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class TicketClassifier:

    def __init__(self, dataset_path="Data/tickets.csv", dataframe=None):

        self.df = (
            dataframe.copy()
            if dataframe is not None
            else pd.read_csv(dataset_path)
        )

        self.df["text"] = (
            self.df["title"].fillna("") + " " +
            self.df["description"].fillna("")
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.X = self.vectorizer.fit_transform(
            self.df["text"]
        )

        self.models = {}

        for column in ["category", "subcategory", "priority", "intent"]:

            model = LogisticRegression(max_iter=1000)
            model.fit(self.X, self.df[column])

            self.models[column] = model

    def classify(self, ticket_text):

        ticket_vector = self.vectorizer.transform([ticket_text])

        result = {}
        confidence_values = []

        for column, model in self.models.items():

            prediction = model.predict(ticket_vector)[0]

            confidence = max(
                model.predict_proba(ticket_vector)[0]
            ) * 100

            result[column] = prediction

            result[column + "_confidence"] = round(
                confidence, 2
            )

            confidence_values.append(confidence)

        result["confidence"] = round(
            sum(confidence_values) / len(confidence_values), 2
        )

        return result
