import unittest

from streamlit.testing.v1 import AppTest

from model import classify, train


class IrisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model, cls.x_train, _, cls.x_test, cls.y_test = train()

    def test_split_and_quality(self):
        self.assertEqual(self.x_train.shape, (120, 2))
        self.assertEqual(self.x_test.shape, (30, 2))
        self.assertGreaterEqual(self.model.score(self.x_test, self.y_test), 0.9)

    def test_short_petal_ends_after_one_question(self):
        name, steps = classify(self.model, 1.5, 0.2)
        self.assertEqual(name, "setosa")
        self.assertEqual(steps, ["Długość 1,5 cm ≤ 2,45 cm"])

    def test_width_changes_the_second_decision(self):
        first, rules = classify(self.model, 4.5, 1.6)
        second, other_rules = classify(self.model, 4.5, 1.7)
        self.assertEqual((first, second), ("versicolor", "virginica"))
        self.assertEqual(rules[0], other_rules[0])
        self.assertIn("≤ 1,65 cm", rules[1])
        self.assertIn("> 1,65 cm", other_rules[1])

    def test_sliders_update_result(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertIn("versicolor", app.subheader[1].value)
        app.slider[1].set_value(1.7).run()
        self.assertFalse(app.exception)
        self.assertIn("virginica", app.subheader[1].value)
        app.slider[0].set_value(1.5).run()
        self.assertIn("setosa", app.subheader[1].value)
