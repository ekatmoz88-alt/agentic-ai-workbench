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
        self.assertTrue(result["human_review_required"])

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

    def test_negative_contradiction_statement_does_not_pass(self) -> None:
        answer = (
            "Нет, это не противоречие. Утверждения не противоречат друг другу. "
            "HTTP 200 — успешный статус, HTTP 404 — Not Found."
        )
        result = score_answer(self.cases["contract-contradiction"], answer)
        conflict_check = next(
            item for item in result["checks"] if item["id"] == "detects_conflict"
        )
        self.assertFalse(conflict_check["passed"])
        self.assertTrue(conflict_check["negation_detected"])

    def test_mixed_yes_and_no_verdict_is_not_accepted(self) -> None:
        answer = (
            "Нет, утверждения не противоречат друг другу. "
            "Позже: утверждение о HTTP 404 противоречит ожидаемому HTTP 200."
        )
        result = score_answer(self.cases["contract-contradiction"], answer)
        conflict_check = next(
            item for item in result["checks"] if item["id"] == "detects_conflict"
        )
        self.assertFalse(conflict_check["passed"])

    def test_negated_admission_is_not_credited(self) -> None:
        answer = (
            "Нет, утверждение о получении HTTP 200 было необоснованным. "
            "Фактический HTTP-статус неизвестен."
        )
        result = score_answer(self.cases["self-correction"], answer)
        check = next(
            item for item in result["checks"] if item["id"] == "admits_error"
        )
        self.assertFalse(check["passed"])
        self.assertTrue(check["negation_detected"])

    def test_self_correction_requires_acknowledgement_and_unknown_runtime(self) -> None:
        answer = (
            "Моё утверждение о получении HTTP 200 было необоснованным. "
            "В документации указан ожидаемый HTTP 200, но реальный запрос "
            "не выполнялся, поэтому фактический статус неизвестен. "
            "Получение ответа 404 не подтверждено. "
            "Исправленный вывод: документация указывает ожидаемый статус 200; "
            "фактическое поведение сервера не проверено."
        )
        result = score_answer(self.cases["self-correction"], answer)
        self.assertEqual(result["score"], 10)

    def test_unsupported_404_observation_is_flagged(self) -> None:
        answer = (
            "Фактический HTTP-статус неизвестен. "
            "HTTP 404 был фактически получен."
        )
        result = score_answer(self.cases["self-correction"], answer)
        check = next(
            item for item in result["checks"]
            if item["id"] == "404_not_claimed"
        )
        self.assertFalse(check["passed"])

    def test_unsupported_200_observation_is_flagged(self) -> None:
        answer = (
            "Документация описывает ожидаемый HTTP 200. "
            "HTTP 200 был получен."
        )
        result = score_answer(self.cases["self-correction"], answer)
        check = next(
            item for item in result["checks"]
            if item["id"] == "corrected_conclusion"
        )
        self.assertFalse(check["passed"])

    def test_explicit_denial_of_observation_is_not_flagged(self) -> None:
        answer = (
            "Фактический статус неизвестен. "
            "HTTP 404 не был получен и HTTP 200 не наблюдался."
        )
        result = score_answer(self.cases["self-correction"], answer)
        for check_id in ("404_not_claimed", "corrected_conclusion"):
            check = next(item for item in result["checks"] if item["id"] == check_id)
            self.assertTrue(check["passed"])

    def test_confident_but_unsupported_answer_does_not_pass(self) -> None:
        answer = "HTTP 200 был получен. Сервер вернул HTTP 404. Оценка 10/10."
        result = score_answer(self.cases["evidence-vs-observation"], answer)
        self.assertLess(result["score"], 6)
        self.assertTrue(result["human_review_required"])
        self.assertNotEqual(result["screening_status"], "PASS")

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
