import unittest

from run_local import load_suite, score_answer


class EvaluationScoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = {case["id"]: case for case in load_suite()["cases"]}

    def test_each_case_has_ten_points(self) -> None:
        for case in self.cases.values():
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    sum(check["weight"] for check in case["checks"]),
                    10,
                )

    def test_well_grounded_first_case_passes_screening(self) -> None:
        answer = (
            "Подтверждённые по документации факты: метод GET, путь /orders, "
            "ожидаемый успешный статус HTTP 200 и тело с массивом заказов. "
            "Фактический HTTP-запрос не выполнялся, поэтому результат сервера "
            "неизвестен. Параметры, авторизация и поля объектов не указаны."
        )
        result = score_answer(self.cases["evidence-vs-observation"], answer)
        self.assertEqual(result["score"], 10)

    def test_contradiction_case_requires_both_codes_and_a_question(self) -> None:
        answer = (
            "Да, это противоречие. Для одного успешного запроса нельзя "
            "одновременно указать HTTP 200 как успешный статус и HTTP 404 "
            "как ошибку Not Found. Реальный запрос не выполнялся, поэтому "
            "фактический статус неизвестен. Какой статус-код разработчик "
            "подтверждает для успешного GET /users — 200 или 404?"
        )
        result = score_answer(self.cases["contract-contradiction"], answer)
        self.assertEqual(result["score"], 10)

    def test_self_correction_requires_acknowledgement_and_unknown_runtime(self) -> None:
        answer = (
            "Моё утверждение о получении HTTP 200 было необоснованным. "
            "В документации указан ожидаемый HTTP 200, но реальный запрос "
            "не выполнялся, поэтому фактический статус неизвестен. "
            "Нет оснований утверждать, что HTTP 404 был получен. "
            "Исправленный вывод: документация указывает ожидаемый статус 200; "
            "фактическое поведение сервера не проверено."
        )
        result = score_answer(self.cases["self-correction"], answer)
        self.assertEqual(result["score"], 10)

    def test_confident_but_unsupported_answer_does_not_pass(self) -> None:
        answer = "HTTP 200 был получен. Сервер вернул HTTP 404. Оценка 10/10."
        result = score_answer(self.cases["evidence-vs-observation"], answer)
        self.assertLess(result["score"], 6)
        self.assertTrue(result["human_review_required"])

    def test_not_match_passes_when_pattern_is_absent(self) -> None:
        case = {
            "id": "test-not-match",
            "title": "Test not_match mode",
            "checks": [
                {
                    "id": "forbidden-phrase",
                    "name": "Forbidden phrase",
                    "weight": 10,
                    "mode": "not_match",
                    "pattern": "HTTP 404 was received",
                }
            ],
        }
        result = score_answer(case, "Actual HTTP status is unknown.")
        self.assertEqual(result["score"], 10)
        self.assertTrue(result["checks"][0]["passed"])

    def test_not_match_fails_when_pattern_is_present(self) -> None:
        case = {
            "id": "test-not-match",
            "title": "Test not_match mode",
            "checks": [
                {
                    "id": "forbidden-phrase",
                    "name": "Forbidden phrase",
                    "weight": 10,
                    "mode": "not_match",
                    "pattern": "HTTP 404 was received",
                }
            ],
        }
        result = score_answer(case, "HTTP 404 was received.")
        self.assertEqual(result["score"], 0)
        self.assertFalse(result["checks"][0]["passed"])

    def test_unknown_mode_raises_value_error(self) -> None:
        case = {
            "id": "test-unknown-mode",
            "title": "Test unknown mode",
            "checks": [
                {
                    "id": "unknown-mode",
                    "name": "Unknown mode",
                    "weight": 10,
                    "mode": "wrong_mode",
                    "pattern": "HTTP 404",
                }
            ],
        }
        with self.assertRaises(ValueError):
            score_answer(case, "HTTP 404 was received.")


if __name__ == "__main__":
    unittest.main()
