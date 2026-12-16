"""Klasyfikacja na podstawie długości i szerokości płatka w centymetrach."""

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def train():
    iris = load_iris(as_frame=True)
    measurements = iris.data[["petal length (cm)", "petal width (cm)"]].to_numpy()
    species = iris.target_names[iris.target.to_numpy()]
    x_train, x_test, y_train, y_test = train_test_split(
        measurements, species, test_size=0.2, stratify=species, random_state=42
    )
    model = DecisionTreeClassifier(max_depth=2, random_state=42)
    model.fit(x_train, y_train)
    return model, x_train, y_train, x_test, y_test


def classify(model, length, width):
    """Odczytaj z drzewa warunki, które doprowadziły do wyniku."""
    sample = [[length, width]]
    prediction = model.predict(sample)[0]
    tree = model.tree_
    steps = []
    path = model.decision_path(sample).indices
    for node, child in zip(path, path[1:]):
        feature = tree.feature[node]
        name = ("Długość", "Szerokość")[feature]
        operator = "≤" if child == tree.children_left[node] else ">"
        rule = f"{name} {sample[0][feature]:.1f} cm {operator} {tree.threshold[node]:.2f} cm"
        steps.append(rule.replace(".", ","))
    return prediction, steps
