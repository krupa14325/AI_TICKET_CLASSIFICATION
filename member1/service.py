
from member1.analyzer import TicketClassifier
from member1.similarity import TicketSimilarity


class TicketAnalyzer:

    def __init__(self):
        self.classifier = TicketClassifier()
        self.similarity = TicketSimilarity()

    def analyze(self, ticket_text):

        classification = self.classifier.classify(ticket_text)

        similar_tickets = self.similarity.find_similar(
            ticket_text,
            top_k=3
        )

        return {
            "classification": classification,
            "similar_tickets": similar_tickets
        }
