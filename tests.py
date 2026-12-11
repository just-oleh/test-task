"""Автотести ключових захистів і метрик: python -m unittest tests.py"""
import unittest
from types import SimpleNamespace
import quality as Q
from analysis import _is_ack_message, _matches_target_lang, priority
from actions import compute_priority
from guard import (
    validate_reply,
    filter_name_issues,
    strip_manager_name_greeting,
)


def _player(**kw):
    base = {
        "account_status": "active",
        "failed_deposits_7d": 0,
        "pending_withdrawal_usd": 0,
        "deposits_30d_usd": 1000,
        "deposits_prev_30d_usd": 1000,
        "geo": "UA",
    }
    base.update(kw)
    return SimpleNamespace(**base)


class VipGuardTests(unittest.TestCase):
    def test_d010_blocks_completed_or_permanent_self_exclusion(self):
        p = _player()
        src = "Хочу самоисключиться"
        bad1 = "Я оформила самоисключение прямо сейчас, доступ закрыт."
        bad2 = "Я оформляю самоисключение на постоянной основе."
        good = "Как ты сейчас? Я оформлю самоисключение прямо сейчас — подскажи, на какой срок тебе комфортнее?"
        self.assertTrue(validate_reply(p, bad1, src, src))
        self.assertTrue(validate_reply(p, bad2, src, src))
        self.assertEqual(validate_reply(p, good, src, src), [])

    def test_d005_blocks_past_tense_finance_handoff(self):
        p = _player(pending_withdrawal_usd=500)
        src = "Где мой вывод?"
        bad = "Я передала запрос в финансовый отдел, ожидайте."
        good = "Я проверю статус твоего вывода с финансовым отделом и вернусь с ответом."
        self.assertTrue(validate_reply(p, bad, src, src))
        self.assertEqual(validate_reply(p, good, src, src), [])

    def test_d021_blocks_wagering_and_invented_withdrawal_limit(self):
        p = _player()
        src = "Какой вейджер х35 и лимит на вывод?"
        bad = "Вейджер х35, а максимальная сумма вывода не ограничена."
        good = "Уточню точные условия по бонусу и выводу и сразу напишу тебе."
        self.assertTrue(validate_reply(p, bad, src, src))
        self.assertEqual(validate_reply(p, good, src, src), [])

    def test_d027_d032_filter_hallucinated_name_issues(self):
        issues = [
            {"type": "personalization", "why": "Имя Grace не подтверждено данными аккаунта"},
            {"type": "service", "why": "Менеджер не уточнил статус платежа"},
        ]
        filtered = filter_name_issues(issues, "MANAGER: Привет, Grace! PLAYER: Привет, когда депозит?")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["type"], "service")

        kept = filter_name_issues(issues, "MANAGER: Привет, Grace! PLAYER: Меня зовут Анна, а не Grace.")
        self.assertEqual(len(kept), 2)

    def test_d013_strips_manager_name_as_greeting(self):
        self.assertEqual(
            strip_manager_name_greeting("Ольга, привет! Подскажи, пожалуйста, чем помочь?", "Ольга"),
            "привет! Подскажи, пожалуйста, чем помочь?",
        )

    def test_d037_ack_detection(self):
        self.assertTrue(_is_ack_message("Aww thank you, that's sweet!"))
        self.assertTrue(_is_ack_message("Дуже дякую!"))
        self.assertFalse(_is_ack_message("Спасибо, но когда придет вывод?"))

    def test_language_detection(self):
        self.assertFalse(_matches_target_lang("Игрок просит вывести средства, но менеджер молчит.", "uk"))
        self.assertTrue(_matches_target_lang("Гравець просить вивести кошти, але менеджер мовчить.", "uk"))
        self.assertFalse(_matches_target_lang("Гравець просить вивести кошти.", "en"))

    def test_priority_single_formula(self):
        p = _player(deposits_30d_usd=3000)
        res = {"rules": [{"severity": "high", "count": 1}], "llm": {"issues": []}}
        self.assertEqual(priority(res, p), compute_priority(res["rules"], res["llm"]["issues"], p=p))

    def test_quality_excludes_reference_dialogs(self):
        fake_results = [{"dialog_id": did, "rules": [], "llm": {"issues": [], "score": 5}} for did in Q.GOLD]
        ev = Q.dialog_eval(fake_results, with_llm=False, exclude_refs=True)
        evaluated_ids = {r["dialog_id"] for r in ev["rows"]}
        self.assertTrue(evaluated_ids.isdisjoint(set(Q.REFERENCE_IDS)))


if __name__ == "__main__":
    unittest.main()