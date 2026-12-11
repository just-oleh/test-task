"""База фактів: єдине, що можна називати «правилами компанії».
Джерело кожного факту: те, що самі менеджери стверджують у діалогах (id діалогу поруч).
Регламенту в даних немає, тому факти можуть бути неповними, а суперечності між ними показані окремо."""

KB = [
    {"src": "D039, D027, D038",
     "en": "Weekly cashback is 10% of the week's net loss (deposits minus withdrawals minus balance), Monday to Sunday, credited on Monday before 14:00, with no wagering.",
     "uk": "Щотижневий кешбек: 10% від чистого програшу за тиждень (депозити мінус виведення мінус залишок), пн–нд, нараховується в понеділок до 14:00, без вейджера.",
     "ru": "Еженедельный кэшбэк: 10% от чистого проигрыша за неделю (депозиты минус выводы минус остаток), пн–вс, начисляется в понедельник до 14:00, без вейджера."},
    {"src": "D018",
     "en": "VIP benefits stated at onboarding: accelerated withdrawals up to 24 hours, personal bonuses tailored to the player's games, a personal manager available 10:00-22:00.",
     "uk": "VIP-переваги з онбордингу: прискорені виведення до 24 годин, персональні бонуси під гру, персональний менеджер на зв'язку 10:00–22:00.",
     "ru": "VIP-преимущества из онбординга: ускоренные выводы до 24 часов, персональные бонусы под игру, персональный менеджер на связи 10:00–22:00."},
    {"src": "D026, D007",
     "en": "A withdrawal with all documents in place is usually paid within about 24 hours; a manager can ask finance to prioritise it. A missing document (for example proof of address) blocks it.",
     "uk": "Виведення з усіма документами зазвичай іде до 24 годин; менеджер може попросити фінансистів взяти його в пріоритет. Брак документа (наприклад, підтвердження адреси) блокує виведення.",
     "ru": "Вывод при наличии всех документов обычно уходит до 24 часов; менеджер может попросить финансистов взять его в приоритет. Нехватка документа (например, подтверждения адреса) блокирует вывод."},
    {"src": "D005",
     "en": "A manager said withdrawals of 10,000 and above take up to 5 working days (said during a retention push, unverified, conflicts with the 24-hour claim).",
     "uk": "Менеджер сказав, що виведення від 10 000 йдуть до 5 робочих днів (сказано під час спроби утримати гравця, не підтверджено, суперечить «24 годинам»).",
     "ru": "Менеджер сказал, что вывод от 10 000 идёт до 5 рабочих дней (сказано при попытке удержать игрока, не подтверждено, противоречит «24 часам»)."},
    {"src": "D012",
     "en": "The daily withdrawal limit is 5,000; a larger sum can be withdrawn in parts.",
     "uk": "Добовий ліміт виведення 5 000; більшу суму можна вивести частинами.",
     "ru": "Суточный лимит вывода 5 000; бо́льшую сумму можно вывести частями."},
    {"src": "D028",
     "en": "A card deposit limit of 1,000 is a payment-method limit, not the casino's; bank transfer allows up to 5,000 per deposit.",
     "uk": "Ліміт картки 1 000 належить платіжному методу, а не нам; банківський переказ дозволяє до 5 000 за раз.",
     "ru": "Лимит карты 1 000 относится к платёжному методу, не к нам; банковский перевод позволяет до 5 000 за раз."},
    {"src": "D002",
     "en": "For failed Interac deposits, the e-mail option can work when online banking fails; if it still fails the manager passes it to payments.",
     "uk": "Якщо Interac через онлайн-банкінг не проходить, може спрацювати варіант з e-mail; якщо ні, менеджер передає в платежі.",
     "ru": "Если Interac через онлайн-банкинг не проходит, может сработать вариант с e-mail; если нет, менеджер передаёт в платежи."},
    {"src": "D011, D004, D009",
     "en": "A manager can start self-exclusion immediately (6 months, 1 year or permanent) and can set a deposit limit or a short cool-off at the player's request.",
     "uk": "Менеджер може одразу оформити самовиключення (6 місяців, 1 рік або назавжди), а за проханням гравця поставити депозитний ліміт чи коротку паузу.",
     "ru": "Менеджер может сразу оформить самоисключение (6 месяцев, 1 год или навсегда), а по просьбе игрока поставить депозитный лимит или короткую паузу."},
    {"src": "D011",
     "en": "For Australian players the free 24/7 support line is Gambling Help Online (gamblinghelponline.org.au). No equivalent is known for other regions: do not invent one.",
     "uk": "Для гравців з Австралії безкоштовна лінія 24/7: Gambling Help Online (gamblinghelponline.org.au). Для інших регіонів аналога в даних немає: не вигадувати.",
     "ru": "Для игроков из Австралии бесплатная линия 24/7: Gambling Help Online (gamblinghelponline.org.au). Для других регионов аналога в данных нет: не выдумывать."},
    {"src": "D030",
     "en": "An expired bonus can be reactivated for another 7 days on the same terms at the manager's discretion.",
     "uk": "Прострочений бонус менеджер може за власним рішенням реактивувати ще на 7 днів на тих самих умовах.",
     "ru": "Просроченный бонус менеджер может по своему решению реактивировать ещё на 7 дней на тех же условиях."},
    {"src": "D022, D003, D021",
     "en": "Wagering differs by offer: x20 (D022), x30 (D003), x35 (D021, a manager was unsure). Never quote wagering unless the exact offer is known.",
     "uk": "Вейджер залежить від пропозиції: x20 (D022), x30 (D003), x35 (D021, менеджер не був певен). Не називати вейджер, поки не відома конкретна пропозиція.",
     "ru": "Вейджер зависит от предложения: x20 (D022), x30 (D003), x35 (D021, менеджер не был уверен). Не называть вейджер, пока не известно конкретное предложение."},
]

CONFLICTS = [
    {"uk": "Терміни виведення: «до 24 годин» (D018, D026) проти «до 5 робочих днів» для сум від 10 тис. (D005).",
     "en": "Withdrawal times: «up to 24 hours» (D018, D026) vs «up to 5 working days» for 10k and above (D005).",
     "ru": "Сроки вывода: «до 24 часов» (D018, D026) против «до 5 рабочих дней» для сумм от 10 тыс. (D005)."},
    {"uk": "Вейджер: x20 (D022), x30 (D003), x35 (D021). Незрозуміло, чи це різні пропозиції, чи менеджери розходяться.",
     "en": "Wagering: x20 (D022), x30 (D003), x35 (D021). Unclear whether these are different offers or managers disagreeing.",
     "ru": "Вейджер: x20 (D022), x30 (D003), x35 (D021). Непонятно, это разные предложения или менеджеры расходятся."},
]

def kb_block():
    lines = "\n".join(f"- {k['en']} (source: {k['src']})" for k in KB)
    return ("KNOWN COMPANY FACTS (stated by managers in the conversations; the ONLY company facts you may rely on; they may be incomplete):\n"
            + lines + "\nAnything not listed here or in the account data is unknown: do not state it.")
