def main():
    print("Service test started")

    from member1.service import TicketAnalyzer

    print("TicketAnalyzer imported successfully")

    analyzer = TicketAnalyzer()

    print("TicketAnalyzer initialized successfully")

    ticket = input("Enter your IT ticket: ")

    result = analyzer.analyze(ticket)

    print("\nFINAL RESULT:")
    print(result)

    print("\nService test completed")


if __name__ == "__main__":
    main()