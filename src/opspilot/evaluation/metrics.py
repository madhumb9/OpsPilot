def calculate_accuracy(expected: list, predicted: list) -> float:

    if len(expected) != len(predicted):
        raise ValueError("Both lists must have the same length.")

    if not expected:
        return 0.0

    correct = 0

    for actual, prediction in zip(expected, predicted):
        if actual == prediction:
            correct += 1

    accuracy = (correct / len(expected)) * 100

    return round(accuracy, 2)