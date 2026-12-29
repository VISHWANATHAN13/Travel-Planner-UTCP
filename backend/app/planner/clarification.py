from app.schemas.trip import ClarificationQuestion, TripRequest


def find_clarification_questions(
    trip: TripRequest,
) -> list[ClarificationQuestion]:
    questions: list[ClarificationQuestion] = []

    if not trip.destination:
        questions.append(
            ClarificationQuestion(
                field="destination",
                question="Which city would you like to visit?",
            )
        )

    if not trip.start_date or not trip.end_date:
        questions.append(
            ClarificationQuestion(
                field="dates",
                question="What are your trip start and end dates?",
            )
        )

    if trip.travelers is None:
        questions.append(
            ClarificationQuestion(
                field="travelers",
                question="How many people are travelling?",
            )
        )

    if trip.budget is None:
        questions.append(
            ClarificationQuestion(
                field="budget",
                question="What is your approximate total trip budget?",
            )
        )

    if trip.budget is not None and not trip.currency:
        questions.append(
            ClarificationQuestion(
                field="currency",
                question="Which currency should be used for the budget?",
            )
        )

    if not trip.interests:
        questions.append(
            ClarificationQuestion(
                field="interests",
                question="What kinds of activities interest you?",
                options=[
                    "history",
                    "food",
                    "nature",
                    "shopping",
                    "art",
                    "nightlife",
                    "family",
                ],
            )
        )

    if not trip.transport_preference:
        questions.append(
            ClarificationQuestion(
                field="transport_preference",
                question="How would you prefer to travel around the city?",
                options=[
                    "walking",
                    "public_transport",
                    "taxi",
                    "rental_car",
                    "mixed",
                    "decide_for_me",
                ],
            )
        )

    return questions