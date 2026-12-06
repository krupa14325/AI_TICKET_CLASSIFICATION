import json

from ai_engine.pipeline import TicketAssistant


def main() -> None:
    ticket = input("Enter your IT ticket: ").strip()

    if not ticket:
        print("No ticket provided.")
        return

    assistant = TicketAssistant()
    result = assistant.analyze(ticket)

    print(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    main()
