
from opspilot.evaluation.dataset import EVALUATION_DATASET
from opspilot.evaluation.metrics import calculate_accuracy
from opspilot.agents.classifier import classify_incident
from opspilot.api.schemas import IncidentRequest
from opspilot.agents.classifier import calculate_priority
from opspilot.api.schemas import Impact, Urgency,Priority


def run_evaluation():

    expected_categories = []
    predicted_categories = []

    print("\n========== OpsPilot Classification Evaluation ==========\n")

    for item in EVALUATION_DATASET:

        # Create an incident request
        incident = IncidentRequest(
            title=item["title"],
            description=item["description"],
            service=item["service"],
            affected_users=item["affected_users"],
            reported_by=item["reported_by"]
        )

        # Get prediction from Gemini
        result = classify_incident(incident)

        expected = item["expected_category"]
        predicted = result.category.value

        expected_categories.append(expected)
        predicted_categories.append(predicted)

        status = "CORRECT" if expected == predicted else "INCORRECT"

        print(f"Incident: {item['title']}")
        print(f"Expected: {expected}")
        print(f"Predicted: {predicted}")
        print(f"Result: {status}")
        print("-" * 45)

    # Calculate accuracy
    accuracy = calculate_accuracy(
        expected_categories,
        predicted_categories
    )

    print("\n========== Evaluation Summary ==========")
    print(f"Total Incidents: {len(EVALUATION_DATASET)}")
    print(f"Correct Predictions: {sum(1 for e, p in zip(expected_categories, predicted_categories) if e == p)}")
    print(f"Classification Accuracy: {accuracy}%")



def run_priority_evaluation():

    test_cases = [
        (Impact.HIGH, Urgency.HIGH, Priority.P1),
        (Impact.HIGH, Urgency.MEDIUM, Priority.P2),
        (Impact.HIGH, Urgency.LOW, Priority.P2),
        (Impact.MEDIUM, Urgency.HIGH, Priority.P2),
        (Impact.MEDIUM, Urgency.MEDIUM, Priority.P3),
        (Impact.MEDIUM, Urgency.LOW, Priority.P3),
        (Impact.LOW, Urgency.HIGH, Priority.P3),
        (Impact.LOW, Urgency.MEDIUM, Priority.P3),
        (Impact.LOW, Urgency.LOW, Priority.P4),
    ]

    correct = 0

    print("\n========== Priority Evaluation ==========\n")

    for impact, urgency, expected in test_cases:

        predicted = calculate_priority(impact, urgency)

        if predicted == expected:
            correct += 1
            status = "CORRECT"
        else:
            status = "INCORRECT"

        print(
            f"Impact: {impact.value} | "
            f"Urgency: {urgency.value} | "
            f"Expected: {expected.value} | "
            f"Predicted: {predicted.value} | "
            f"{status}"
        )

    # Test the special security rule
    security_priority = calculate_priority(
        Impact.LOW,
        Urgency.LOW,
        active_security_suspicion=True
    )

    if security_priority == Priority.P1:
        correct += 1
        print("Security rule: CORRECT")
    else:
        print("Security rule: INCORRECT")

    total = len(test_cases) + 1
    accuracy = (correct / total) * 100

    print("\nPriority Evaluation Summary")
    print(f"Total Tests: {total}")
    print(f"Correct: {correct}")
    print(f"Priority Accuracy: {accuracy:.2f}%")

if __name__ == "__main__":
    run_evaluation()
    run_priority_evaluation()

