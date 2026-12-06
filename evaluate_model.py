
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

print("Loading dataset...")

# Load dataset
df = pd.read_csv("data/tickets.csv")

# Combine title and description
df["text"] = (
    df["title"].fillna("") + " " +
    df["description"].fillna("")
)

X = df["text"]
y = df["category"]

print("Total tickets:", len(df))
print("\nCategory distribution:")
print(y.value_counts())

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.4,
    random_state=42,
    stratify=y
)

print("\nTraining tickets:", len(X_train))
print("Testing tickets:", len(X_test))

# Convert text into numerical features
vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2)
)

X_train_vector = vectorizer.fit_transform(X_train)
X_test_vector = vectorizer.transform(X_test)

# Train classification model
model = LogisticRegression(max_iter=1000)
model.fit(X_train_vector, y_train)

# Predict categories
predictions = model.predict(X_test_vector)

# Calculate evaluation metrics
print("\n========== MODEL EVALUATION ==========")

print("Accuracy:",
      round(accuracy_score(y_test, predictions) * 100, 2), "%")

print("Precision:",
      round(precision_score(y_test, predictions, average="macro",
                            zero_division=0) * 100, 2), "%")

print("Recall:",
      round(recall_score(y_test, predictions, average="macro",
                         zero_division=0) * 100, 2), "%")

print("F1 Score:",
      round(f1_score(y_test, predictions, average="macro",
                     zero_division=0) * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nEvaluation completed!")
