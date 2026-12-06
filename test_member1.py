
from member1.analyzer import TicketClassifier
from member1.similarity import TicketSimilarity


def main():

    classifier = TicketClassifier()
    similarity = TicketSimilarity()

    ticket = input("\nEnter your IT ticket: ")

    print("\nINPUT TICKET:", ticket)

    print("\n--- TICKET CLASSIFICATION ---")

    classification = classifier.classify(ticket)

    for key, value in classification.items():
        print(key, ":", value)

    print("\n--- SIMILAR HISTORICAL TICKETS ---")

    similar_tickets = similarity.find_similar(ticket)

    for item in similar_tickets:
        print(item)


if __name__ == "__main__":
    main()
