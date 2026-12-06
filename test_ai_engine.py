
from ai_engine.generator import generate_answer


def main():

    query = """
    I am unable to log in to my Outlook account.
    It says my password is incorrect.
    """

    context = """
    Ticket ID: T002
    Issue: Outlook login failure
    Resolution: Reset Outlook credentials
    and verify account access.

    Ticket ID: T006
    Issue: Outlook application crashing
    Resolution: Repair Outlook installation.
    """

    print("USER QUESTION:")
    print(query)

    print("\nGENERATING AI RESPONSE...")

    answer = generate_answer(query, context)

    print("\nAI GENERATED ANSWER:")
    print(answer)


if __name__ == "__main__":
    main()
