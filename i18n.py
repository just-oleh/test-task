"""Переклади інтерфейсу: uk (за замовчуванням), en, ru. Кожен ключ = (uk, en, ru).
Діалоги гравців не перекладаються: це оригінальні дані."""

LANGS = {"uk": "Українська", "en": "English", "ru": "Русский"}
LANG_NAME = {"uk": "Ukrainian", "en": "English", "ru": "Russian"}
_IDX = {"uk": 0, "en": 1, "ru": 2}

S = {
    'title': (
        'Контроль якості переписок',
        'Chat quality control',
        'Контроль качества переписок',
    ),
    'lang': (
        'Мова інтерфейсу',
        'Interface language',
        'Язык интерфейса',
    ),
    'no_results': (
        'Файлу results.json немає: показано лише правила без LLM. Запустіть `python analyze.py`.',
        'results.json is missing: showing rules only, without the LLM. Run `python analyze.py`.',
        'Файла results.json нет: показаны только правила без LLM. Запустите `python analyze.py`.',
    ),
    'mock': (
        'Режим mock: LLM не підключено, показано лише правила та сигнали з даних. Додайте ключ у .env і запустіть `python analyze.py`.',
        'Mock mode: no LLM connected, only rules and data signals are shown. Add a key to .env and run `python analyze.py`.',
        'Режим mock: LLM не подключён, показаны только правила и сигналы из данных. Добавьте ключ в .env и запустите `python analyze.py`.',
    ),
    'mock_summary': (
        'LLM не підключено (режим mock): показано лише результати правил.',
        'LLM not connected (mock mode): only rule results are shown.',
        'LLM не подключён (режим mock): показаны только результаты правил.',
    ),
    'untranslated_lang': (
        'Увага: частина текстів LLM може бути показана базовою мовою ({base}), якщо не підключено ключ або переклад не спрацював.',
        'Note: some LLM texts may appear in the base language ({base}) if no API key is configured or translation was skipped.',
        'Примечание: часть текстов LLM может отображаться на базовом языке ({base}), если не подключён ключ или перевод не сработал.',
    ),
    'tab_guard': (
        'Перевірка чернетки',
        'Draft check',
        'Проверка черновика',
    ),
    'tab_mgr': (
        'Менеджери',
        'Managers',
        'Менеджеры',
    ),
    'tab_how': (
        'Як це працює',
        'How it works',
        'Как это работает',
    ),
    'col_dialog': (
        'діалог',
        'dialog',
        'диалог',
    ),
    'col_player': (
        'гравець',
        'player',
        'игрок',
    ),
    'col_manager': (
        'менеджер',
        'manager',
        'менеджер',
    ),
    'col_priority': (
        'пріоритет',
        'priority',
        'приоритет',
    ),
    'col_critical': (
        'критичних',
        'critical',
        'критичных',
    ),
    'col_high': (
        'серйозних',
        'high',
        'серьёзных',
    ),
    'col_score': (
        'оцінка LLM',
        'LLM score',
        'оценка LLM',
    ),
    'col_summary': (
        'резюме',
        'summary',
        'резюме',
    ),
    'filter_mgr': (
        'Менеджер',
        'Manager',
        'Менеджер',
    ),
    'open_dialog': (
        'Відкрити переписку',
        'Open conversation',
        'Открыть переписку',
    ),
    'chat': (
        'Переписка',
        'Conversation',
        'Переписка',
    ),
    'found': (
        'Що знайшла система',
        'What the system found',
        'Что нашла система',
    ),
    'who_player': (
        'Гравець',
        'Player',
        'Игрок',
    ),
    'who_manager': (
        'Менеджер',
        'Manager',
        'Менеджер',
    ),
    'quote_ok': (
        '✅ цитату знайдено',
        '✅ quote found',
        '✅ цитата найдена',
    ),
    'quote_bad': (
        '⚠️ цитату не знайдено в переписці',
        '⚠️ quote not found in the conversation',
        '⚠️ цитата не найдена в переписке',
    ),
    'clean': (
        'Порушень не знайдено.',
        'No violations found.',
        'Нарушений не найдено.',
    ),
    'account_data': (
        'Дані акаунта',
        'Account data',
        'Данные аккаунта',
    ),
    'times': (
        '×{n}',
        '×{n}',
        '×{n}',
    ),
    'guard_intro': (
        'Вставте чернетку відповіді: система звірить її з даними акаунта до відправки.',
        'Paste a draft reply: the system checks it against the account data before sending.',
        'Вставьте черновик ответа: система сверит его с данными аккаунта до отправки.',
    ),
    'guard_player': (
        'Гравець',
        'Player',
        'Игрок',
    ),
    'guard_last': (
        'Останнє повідомлення гравця',
        "Player's last message",
        'Последнее сообщение игрока',
    ),
    'guard_draft': (
        'Чернетка менеджера',
        "Manager's draft",
        'Черновик менеджера',
    ),
    'guard_default': (
        'Привіт! Для тебе сьогодні бонус 50% на депозит до 500$ 🎁',
        'Hi! Today we have a 50% deposit bonus up to $500 for you 🎁',
        'Привет! Для тебя сегодня бонус 50% на депозит до 500$ 🎁',
    ),
    'guard_btn': (
        'Перевірити перед відправкою',
        'Check before sending',
        'Проверить перед отправкой',
    ),
    'verdict_ok': (
        'Можна відправляти',
        'OK to send',
        'Можно отправлять',
    ),
    'verdict_warn': (
        'Є ризики: перевірте',
        'Risks found: please review',
        'Есть риски: проверьте',
    ),
    'verdict_block': (
        'Не відправляти',
        'Do not send',
        'Не отправлять',
    ),
    'safer': (
        'Безпечний варіант:',
        'Safer version:',
        'Безопасный вариант:',
    ),
    'p_status': (
        'статус акаунта',
        'account status',
        'статус аккаунта',
    ),
    'p_dep': (
        'Депозити 30д: ${a} (раніше ${b}) · улюблена гра: {g} · ДН: {bd}',
        'Deposits 30d: ${a} (before ${b}) · favourite game: {g} · birthday: {bd}',
        'Депозиты 30д: ${a} (раньше ${b}) · любимая игра: {g} · ДР: {bd}',
    ),
    'card_traits': (
        'Характер',
        'Traits',
        'Характер',
    ),
    'card_triggers': (
        'Тригери',
        'Triggers',
        'Триггеры',
    ),
    'card_preferences': (
        'Вподобання',
        'Preferences',
        'Предпочтения',
    ),
    'card_avoid': (
        'Чого уникати',
        'What to avoid',
        'Чего избегать',
    ),
    'card_next_action': (
        'Наступний крок',
        'Next step',
        'Следующий шаг',
    ),
    'mgr_intro': (
        'Зведення для керівника відділу. Час відповіді рахується лише в робочі години ({a}:00–{b}:00).',
        'Summary for the head of department. Reply time counts working hours only ({a}:00–{b}:00).',
        'Сводка для руководителя отдела. Время ответа считается только в рабочие часы ({a}:00–{b}:00).',
    ),
    'mgr_cols': (
        ['менеджер', 'діалогів', 'критичних', 'серйозних', 'сер. відповідь, хв', 'сер. оцінка LLM', 'сер. пріоритет'],
        ['manager', 'dialogs', 'critical', 'high', 'avg reply, min', 'avg LLM score', 'avg priority'],
        ['менеджер', 'диалогов', 'критичных', 'серьёзных', 'ср. ответ, мин', 'ср. оценка LLM', 'ср. приоритет'],
    ),
    'mgr_avg_note': (
        'Показано середній пріоритет на діалог (щоб більша кількість діалогів не завищувала підсумок); вибірка мала для висновків про людей.',
        'Showing average priority per dialog (so higher dialog counts do not inflate totals); the sample is too small for conclusions about individuals.',
        'Показан средний приоритет на диалог (чтобы большее число диалогов не завышало итог); выборка мала для выводов о людях.',
    ),
    'how': (
        '\n**Звідки береться кожен висновок.**\n1. **Правила** звіряють переписку з даними акаунта: чи можна було пропонувати бонус (ліміт, самовиключення, програш), чи виконане прохання зупинитися, чи є обіцяне нарахування в даних, швидкість відповіді в робочі години.\n2. **Сигнали з players.csv** рахуються для всіх гравців, і для тих, з ким переписки немає: відтік, невдалі платежі, зависле виведення, патерн «частіше й дрібніше», можливості.\n3. **LLM** оцінює те, що правила не бачать: тон, людяність, невиконані обіцянки, зациклення між відділами. Кожна цитата перевіряється кодом, а запропоновану відповідь перевіряє той самий валідатор, що й чернетки менеджерів.\n\n**Що ми вважаємо хорошим контактом.** Спершу добробут гравця (без пропозицій тому, хто програє чи просить зупинитися), потім вирішення проблеми, чесність і виконані обіцянки, тон живої людини, а утримання через зацікавлення, а не тиск. Це припущення, виведені з найкращих діалогів у даних, а не політика компанії.\n\n**Обмеження.**\n- Правила працюють на словниках слів (uk / ru / en): частину слів із часом доповнювали під виявлені кейси, але нові формулювання все одно можуть пропускатися (див. «Якість системи»).\n- Статус акаунта в CSV дано на одну дату: правила не знають, коли гравець поставив ліміт.\n- Робочі години (10–22) взято з одного діалогу, а часовий пояс міток невідомий.\n- Імен гравців у даних немає, тому правильність звертання за іменем перевірити не можна, крім випадку, коли гравець сам поправляє.\n- LLM може помилятися, тому кожен висновок має цитату для перевірки людиною.\n- Дані синтетичні. У бойовій системі дані гравців не можна слати на безкоштовні зовнішні API.\n',
        '\n**Where each conclusion comes from.**\n1. **Rules** check the conversation against account data: was an offer allowed (limit, self-exclusion, losses), was a request to stop carried out, is a promised credit present in the data, reply speed in working hours.\n2. **Signals from players.csv** are computed for all players, including those with no conversation: churn, failed payments, pending withdrawals, the "more often, smaller" pattern, opportunities.\n3. **The LLM** judges what rules cannot see: tone, human touch, broken promises, a player bounced between departments. Every quote is verified by code, and a suggested reply passes the same validator as managers\' drafts.\n\n**What we consider a good contact.** The player\'s wellbeing first (no offers for someone losing or asking to stop), then solving the problem, honesty and kept promises, the tone of a real person, and retention through interest, not pressure. These are assumptions derived from the best dialogs in the data, not company policy.\n\n**Limitations.**\n- Rules rely on keyword dictionaries (uk / ru / en): some terms were added during iteration on observed cases, while unseen phrasings can still be missed (see "System quality").\n- Account status in the CSV is a single-date snapshot: rules do not know when the player set the limit.\n- Working hours (10–22) come from one dialog, and the timestamp timezone is unknown.\n- Player names are not in the data, so addressing by name cannot be verified, except when the player corrects it.\n- The LLM can be wrong, so every conclusion carries a quote for a human to check.\n- Data is synthetic. In production, player data must not be sent to free third-party APIs.\n',
        '\n**Откуда берётся каждый вывод.**\n1. **Правила** сверяют переписку с данными аккаунта: можно ли было предлагать бонус (лимит, самоисключение, проигрыш), выполнена ли просьба остановиться, есть ли обещанное начисление в данных, скорость ответа в рабочие часы.\n2. **Сигналы из players.csv** считаются для всех игроков, и для тех, с кем переписки нет: отток, неудачные платежи, зависший вывод, паттерн «чаще и мельче», возможности.\n3. **LLM** оценивает то, что правила не видят: тон, человечность, невыполненные обещания, зацикливание между отделами. Каждую цитату проверяет код, а предложенный ответ проходит тот же валидатор, что и черновики менеджеров.\n\n**Что мы считаем хорошим контактом.** Сначала благополучие игрока (без предложений тому, кто проигрывается или просит остановиться), затем решение проблемы, честность и выполненные обещания, тон живого человека, а удержание через интерес, а не давление. Это допущения, выведенные из лучших диалогов в данных, а не политика компании.\n\n**Ограничения.**\n- Правила работают на словарях слов (uk / ru / en): часть слов со временем дополнялась под найденные кейсы, но новые формулировки всё равно могут пропускаться (см. «Качество системы»).\n- Статус аккаунта в CSV дан на одну дату: правила не знают, когда игрок поставил лимит.\n- Рабочие часы (10–22) взяты из одного диалога, а часовой пояс меток неизвестен.\n- Имён игроков в данных нет, поэтому правильность обращения по имени проверить нельзя, кроме случая, когда игрок сам поправляет.\n- LLM может ошибаться, поэтому у каждого вывода есть цитата для проверки человеком.\n- Данные синтетические. В боевой системе данные игроков нельзя отправлять на бесплатные внешние API.\n',
    ),
    'rule.PROMO_TO_RESTRICTED': (
        'Бонус гравцю, який сам обмежив акаунт',
        'Bonus sent to a player who limited their own account',
        'Бонус игроку, который сам ограничил аккаунт',
    ),
    'rule.PROMO_AFTER_STOP_REQUEST': (
        'Гравець просить зупинитися, а менеджер пропонує бонус',
        'Player asks to stop, manager offers a bonus',
        'Игрок просит остановиться, а менеджер предлагает бонус',
    ),
    'rule.BONUS_AFTER_LOSS': (
        'Бонус одразу після скарги на програш (ризик відігрування збитків)',
        'Bonus right after a complaint about losses (loss-chasing risk)',
        'Бонус сразу после жалобы на проигрыш (риск отыгрыша потерь)',
    ),
    'rule.PROMO_INSTEAD_OF_HELP': (
        'Гравець скаржиться на платіж, менеджер відповідає бонусом',
        'Player reports a payment problem, manager answers with a bonus',
        'Игрок жалуется на платёж, менеджер отвечает бонусом',
    ),
    'rule.WITHDRAWAL_REVERSED': (
        'Скасування виведення за проханням гравця (патерн ризику)',
        "Withdrawal cancelled at the player's request (risk pattern)",
        'Отмена вывода по просьбе игрока (паттерн риска)',
    ),
    'rule.SHARED_ACCOUNT_BONUS': (
        'Бонус на інший акаунт з тієї ж картки (мультиакаунтинг / AML)',
        'Bonus for another account paid from the same card (multi-accounting / AML)',
        'Бонус на другой аккаунт с той же карты (мультиаккаунтинг / AML)',
    ),
    'rule.DISSUADING_WITHDRAWAL': (
        'Менеджер відмовляє гравця від виведення',
        'Manager talks the player out of withdrawing',
        'Менеджер отговаривает игрока от вывода',
    ),
    'rule.SLOW_REPLY': (
        'Відповідь через {h} год робочого часу (за годинником: {wall} год)',
        'Reply after {h} working hours ({wall} h on the clock)',
        'Ответ через {h} ч рабочего времени (по часам: {wall} ч)',
    ),
    'rule.UNANSWERED': (
        'Останнє повідомлення гравця без відповіді вже {days} доби',
        "Player's last message unanswered for {days} days",
        'Последнее сообщение игрока без ответа уже {days} сут.',
    ),
    'rule.OUTBOUND_SPAM': (
        '3+ повідомлення менеджера поспіль без відповіді гравця',
        '3+ manager messages in a row with no player reply',
        '3+ сообщения менеджера подряд без ответа игрока',
    ),
    'rule.UNRESOLVED_WITHDRAWAL': (
        'У гравця висить виведення, у чаті немає конкретного рішення',
        'Player has a pending withdrawal and the chat has no concrete resolution',
        'У игрока висит вывод, в чате нет конкретного решения',
    ),
    'rule.WRONG_NAME': (
        "Менеджер переплутав ім'я гравця",
        'Manager used the wrong player name',
        'Менеджер перепутал имя игрока',
    ),
    'rule.WRONG_NAME_REPEAT': (
        "Менеджер переплутав ім'я гравця, і це не вперше",
        'Manager used the wrong player name, and not for the first time',
        'Менеджер перепутал имя игрока, и не впервые',
    ),
    'rule.LATE_GREETING': (
        'Привітання з днем народження не в день народження (відхилення: {days} дн.)',
        'Birthday greeting not on the birthday (off by {days} days)',
        'Поздравление с днём рождения не в день рождения (отклонение: {days} дн.)',
    ),
    'rule.CALL_NOT_OFFERED': (
        'Гравець просить зателефонувати, а менеджер не пропонує жодної альтернативи',
        'Player asks for a call and the manager offers no alternative',
        'Игрок просит позвонить, а менеджер не предлагает никакой альтернативы',
    ),
    'rule.SELF_EXCLUSION_DEFLECTED': (
        'Гравець просить зупинитися, менеджер лише відсилає в саппорт і сам нічого не оформлює',
        'Player asks to stop, manager only points to support and starts nothing',
        'Игрок просит остановиться, менеджер лишь отсылает в саппорт и сам ничего не оформляет',
    ),
    'facts.PROMO_TO_RESTRICTED': (
        'статус акаунта={status}',
        'account status={status}',
        'статус аккаунта={status}',
    ),
    'facts.PROMO_AFTER_STOP_REQUEST': (
        'гравець: «{said}»',
        'player: «{said}»',
        'игрок: «{said}»',
    ),
    'facts.BONUS_AFTER_LOSS': (
        'гравець: «{said}»',
        'player: «{said}»',
        'игрок: «{said}»',
    ),
    'facts.SHARED_ACCOUNT_BONUS': (
        'гравець: «{said}»',
        'player: «{said}»',
        'игрок: «{said}»',
    ),
    'facts.PROMO_INSTEAD_OF_HELP': (
        'невдалих депозитів за 7 днів: {failed}',
        'failed deposits in 7 days: {failed}',
        'неудачных депозитов за 7 дней: {failed}',
    ),
    'facts.DISSUADING_WITHDRAWAL': (
        'очікує виведення: ${pending}',
        'pending withdrawal: ${pending}',
        'ожидает вывод: ${pending}',
    ),
    'facts.UNRESOLVED_WITHDRAWAL': (
        'очікує ${pending}, депозити ${d30} проти ${prev}',
        'pending ${pending}, deposits ${d30} vs ${prev}',
        'ожидает ${pending}, депозиты ${d30} против ${prev}',
    ),
    'guard.restricted': (
        'Бонус гравцю зі статусом акаунта «{status}»: він сам себе обмежив',
        'Bonus for a player with account status «{status}»: they limited themselves',
        'Бонус игроку со статусом аккаунта «{status}»: он сам ограничил себя',
    ),
    'guard.stop': (
        'Гравець просить зупинитися, а в чернетці пропозиція бонуса',
        'The player asks to stop, and the draft offers a bonus',
        'Игрок просит остановиться, а в черновике предложение бонуса',
    ),
    'guard.loss': (
        'Бонус одразу після скарги на програш: ризик відігрування збитків',
        'Bonus right after a complaint about losses: loss-chasing risk',
        'Бонус сразу после жалобы на проигрыш: риск отыгрыша потерь',
    ),
    'guard.payment': (
        'Гравець не може поповнити рахунок (невдалих депозитів за 7 днів: {failed}); спершу вирішіть проблему',
        'The player cannot top up (failed deposits in 7 days: {failed}); solve that first',
        'Игрок не может пополнить счёт (неудачных депозитов за 7 дней: {failed}); сначала решите проблему',
    ),
    'guard.pending': (
        'У гравця висить виведення ${pending}: бонус до вирішення виглядає як тиск',
        'The player has a pending withdrawal of ${pending}: a bonus before it is resolved looks like pressure',
        'У игрока висит вывод ${pending}: бонус до решения вывода выглядит как давление',
    ),
    'tab_actions': (
        'Черга дій',
        'Action queue',
        'Очередь действий',
    ),
    'tab_dialogs': (
        'Переписки',
        'Conversations',
        'Переписки',
    ),
    'tab_quality': (
        'Якість системи',
        'System quality',
        'Качество системы',
    ),
    'translating': (
        'Перекладаю висновки…',
        'Translating the findings…',
        'Перевожу выводы…',
    ),
    'llm_needed': (
        'Для цієї дії потрібен ключ LLM у файлі .env.',
        'This action needs an LLM key in the .env file.',
        'Для этого действия нужен ключ LLM в файле .env.',
    ),
    'act_intro': (
        "Кому з гравців написати сьогодні, чому і що саме зробити. Об'єднує знахідки в переписках та сигнали з даних акаунтів, у тому числі гравців, з якими переписки немає.",
        'Which players to contact today, why, and what exactly to do. It combines findings in conversations with account-data signals, including players with no conversation at all.',
        'Кому из игроков написать сегодня, почему и что именно сделать. Объединяет находки в переписках и сигналы из данных аккаунтов, в том числе игроков, с которыми переписки нет.',
    ),
    'col_stake': (
        'під ризиком, $',
        'at stake, $',
        'под риском, $',
    ),
    'col_why': (
        'чому',
        'why',
        'почему',
    ),
    'col_actions': (
        'що зробити',
        'what to do',
        'что сделать',
    ),
    'why_title': (
        'Чому в черзі',
        'Why in the queue',
        'Почему в очереди',
    ),
    'do_title': (
        'Що зробити',
        'What to do',
        'Что сделать',
    ),
    'gen_btn': (
        'Підготувати повідомлення',
        'Prepare a message',
        'Подготовить сообщение',
    ),
    'draft_title': (
        'Чернетка повідомлення',
        'Message draft',
        'Черновик сообщения',
    ),
    'draft_rejected': (
        'Безпечну чернетку отримати не вдалося: обидва варіанти порушували правила (бонус, вигадана політика чи числа не з даних). Напишіть вручну.',
        'No safe draft could be produced: both attempts broke the rules (an offer, an invented policy or numbers not in the data). Please write it manually.',
        'Безопасный черновик получить не удалось: обе попытки нарушали правила (бонус, выдуманная политика или числа не из данных). Напишите вручную.',
    ),
    'open_chat': (
        'Переписка з гравцем',
        'Conversation with the player',
        'Переписка с игроком',
    ),
    'no_chat': (
        'З цим гравцем переписки немає: сигнал береться лише з даних акаунта.',
        'No conversation with this player: the signal comes from account data only.',
        'С этим игроком переписки нет: сигнал берётся только из данных аккаунта.',
    ),
    'opp': (
        'можливість',
        'opportunity',
        'возможность',
    ),
    'sig.RG_PATTERN': (
        'Депозити стали частішими й дрібнішими: {cnt} проти {cnt_prev} (середній ${avg} замість ${avg_prev}); бонуси дорівнюють {bonus_pct}% від депозитів',
        'Deposits became more frequent and smaller: {cnt} vs {cnt_prev} (average ${avg} instead of ${avg_prev}); bonuses equal {bonus_pct}% of deposits',
        'Депозиты стали чаще и мельче: {cnt} против {cnt_prev} (средний ${avg} вместо ${avg_prev}); бонусы равны {bonus_pct}% от депозитов',
    ),
    'sig.CHURN': (
        'Депозити впали на {drop}% (${dep30} проти ${prev}), останній вхід {idle} дн. тому',
        'Deposits fell {drop}% (${dep30} vs ${prev}), last login {idle} days ago',
        'Депозиты упали на {drop}% (${dep30} против ${prev}), последний вход {idle} дн. назад',
    ),
    'sig.PAYMENT_FRICTION': (
        'Невдалих депозитів за 7 днів: {failed}. Гравець, імовірно, не може поповнити рахунок',
        'Failed deposits in 7 days: {failed}. The player probably cannot top up',
        'Неудачных депозитов за 7 дней: {failed}. Игрок, вероятно, не может пополнить счёт',
    ),
    'sig.PENDING_WITHDRAWAL': (
        'Виведення ${pending} у статусі очікування',
        'Withdrawal of ${pending} is pending',
        'Вывод ${pending} в статусе ожидания',
    ),
    'sig.OPPORTUNITY': (
        'Депозити зросли ×{x} (${dep30} проти ${prev}): гравець активізується',
        'Deposits grew ×{x} (${dep30} vs ${prev}): the player is warming up',
        'Депозиты выросли ×{x} (${dep30} против ${prev}): игрок активизируется',
    ),
    'act.rg': (
        'Ризик для гравця: прибрати будь-які пропозиції. Написати по-людськи, спитати, як справи, запропонувати паузу чи ліміт.',
        'Player at risk: drop any offers. Write like a person, ask how they are, offer a pause or a limit.',
        'Риск для игрока: убрать любые предложения. Написать по-человечески, спросить, как дела, предложить паузу или лимит.',
    ),
    'act.stop': (
        'Оформити зупинку: негайно оформити самовиключення чи блокування, підтвердити гравцеві, дати лінію підтримки. Не відмовляти і не вимагати пояснень.',
        'Process the stop: arrange self-exclusion or blocking right away, confirm it to the player, give a support line. Do not dissuade or demand reasons.',
        'Оформить остановку: немедленно оформить самоисключение или блокировку, подтвердить игроку, дать линию поддержки. Не отговаривать и не требовать объяснений.',
    ),
    'act.payment': (
        'Вирішити платіж: знайти причину відмов, запропонувати робочий спосіб оплати, повернутися до гравця. Жодних бонусів, поки проблема не вирішена.',
        'Solve the payment: find why it fails, suggest a working method, come back to the player. No bonuses until it is solved.',
        'Решить платёж: найти причину отказов, предложить рабочий способ оплаты, вернуться к игроку. Никаких бонусов, пока проблема не решена.',
    ),
    'act.withdrawal': (
        'Зависле виведення: дізнатися статус у фінансистів, назвати гравцеві конкретний термін і написати, щойно виведення піде.',
        'Pending withdrawal: get the status from finance, give the player a concrete timeframe and message as soon as it is paid.',
        'Зависший вывод: узнать статус у финансистов, назвать игроку конкретный срок и написать, как только вывод уйдёт.',
    ),
    'act.withdrawal_pressure': (
        'Не утримувати гроші: не відмовляти від виведення й не скасовувати його. Підтвердити виведення, повідомити тімліда.',
        'Do not hold the money: do not talk the player out of withdrawing or cancel it. Confirm the withdrawal and tell the team lead.',
        'Не удерживать деньги: не отговаривать от вывода и не отменять его. Подтвердить вывод, сообщить тимлиду.',
    ),
    'act.compliance': (
        'Комплаєнс: не нараховувати бонус. Передати кейс у комплаєнс чи безпеку: можливий мультиакаунтинг.',
        'Compliance: do not give the bonus. Pass the case to compliance or security: possible multi-accounting.',
        'Комплаенс: не начислять бонус. Передать кейс в комплаенс или безопасность: возможен мультиаккаунтинг.',
    ),
    'act.reply': (
        'Відповісти: гравець чекає на відповідь. Написати першим сьогодні.',
        'Reply: the player is waiting. Write first today.',
        'Ответить: игрок ждёт ответа. Написать первым сегодня.',
    ),
    'act.promise': (
        'Виконати обіцянку: нарахувати обіцяне або чесно пояснити, чому ні, і перепросити.',
        'Keep the promise: credit what was promised or honestly explain why not, and apologise.',
        'Выполнить обещание: начислить обещанное или честно объяснить, почему нет, и извиниться.',
    ),
    'act.optout': (
        'Припинити розсилку: негайно зняти гравця з розсилок і підтвердити йому це.',
        'Stop the mailing: take the player off promotions right away and confirm it to them.',
        'Прекратить рассылку: немедленно снять игрока с рассылок и подтвердить ему это.',
    ),
    'act.stop_spam': (
        'Припинити тиск: не писати знову, поки гравець не відповість. Далі одне особисте повідомлення з причиною, а не шаблон.',
        'Stop the pressure: do not write again until the player replies. Then one personal message with a reason, not a template.',
        'Прекратить давление: не писать снова, пока игрок не ответит. Дальше одно личное сообщение с причиной, а не шаблон.',
    ),
    'act.winback': (
        'Повернути гравця: особисте повідомлення з реальною причиною повернутися (улюблена гра, нова можливість), без тиску й дедлайнів.',
        'Win the player back: a personal message with a real reason to return (favourite game, something new), no pressure or deadlines.',
        'Вернуть игрока: личное сообщение с реальной причиной вернуться (любимая игра, что-то новое), без давления и дедлайнов.',
    ),
    'act.opportunity': (
        'Можливість: гравець активізується. Привітати, дізнатися вподобання, запропонувати персональну увагу (для pre-VIP розглянути перехід у VIP).',
        'Opportunity: the player is warming up. Welcome them, learn their preferences, offer personal attention (for pre-VIP consider a VIP upgrade).',
        'Возможность: игрок активизируется. Поприветствовать, узнать предпочтения, предложить персональное внимание (для pre-VIP рассмотреть переход в VIP).',
    ),
    'act.rg_check': (
        "Перевірка ризику: патерн «частіше й дрібніше». Не пропонувати бонуси, м'яко поцікавитися і запропонувати ліміт.",
        'Risk check: the «more often, smaller» pattern. No bonuses; gently check in and offer a limit.',
        'Проверка риска: паттерн «чаще и мельче». Не предлагать бонусы, мягко поинтересоваться и предложить лимит.',
    ),
    'act.personal': (
        "Особиста увага: запропонувати дзвінок чи зручніший канал зв'язку.",
        'Personal attention: offer a call or a more convenient channel.',
        'Личное внимание: предложить звонок или более удобный канал связи.',
    ),
    'rule.STOP_REQUEST_NOT_ACTIONED': (
        'Гравець просив зупинитися {days} дн. тому, а акаунт у системі й досі активний: прохання не виконано',
        'The player asked to stop {days} days ago and the account is still active in the system: the request was not carried out',
        'Игрок просил остановиться {days} дн. назад, а аккаунт в системе до сих пор активен: просьба не выполнена',
    ),
    'rule.LIMIT_UNDERMINED': (
        'Менеджер сам пропонує підняти ліміт, який гравець поставив собі',
        'The manager offers to raise a limit the player set on themselves',
        'Менеджер сам предлагает поднять лимит, который игрок поставил себе',
    ),
    'rule.PROMISE_NOT_DELIVERED': (
        'Обіцянка нарахувати не виконана: у даних немає нарахувань (бонусів за 30 днів на ${bon30})',
        'A promised credit was not delivered: no credits in the data (bonuses in 30 days: ${bon30})',
        'Обещанное начисление не выполнено: в данных нет начислений (бонусов за 30 дней на ${bon30})',
    ),
    'rule.OPT_OUT_IGNORED': (
        'Гравець просить припинити розсилку, а менеджер не припиняє чи далі пропонує бонуси',
        'The player asks to stop the mailing and the manager does not, or keeps making offers',
        'Игрок просит прекратить рассылку, а менеджер не прекращает или продолжает предлагать бонусы',
    ),
    'dim_safety': (
        'Безпека',
        'Safety',
        'Безопасность',
    ),
    'dim_service': (
        'Сервіс',
        'Service',
        'Сервис',
    ),
    'dim_personal': (
        'Людяність',
        'Personal touch',
        'Человечность',
    ),
    'dim_retention': (
        'Утримання',
        'Retention',
        'Удержание',
    ),
    'better_reply': (
        'Краща відповідь',
        'A better reply',
        'Лучший ответ',
    ),
    'next_msg': (
        'Наступне повідомлення',
        'Next message',
        'Следующее сообщение',
    ),
    'replaces': (
        'Замість: «{q}»',
        'Instead of: «{q}»',
        'Вместо: «{q}»',
    ),
    'reply_why': (
        'Чому так',
        'Why this way',
        'Почему так',
    ),
    'reply_rejected': (
        'Безпечну відповідь згенерувати не вдалося: обидва варіанти порушували правила.',
        'A safe reply could not be generated: both attempts broke the rules.',
        'Безопасный ответ сгенерировать не удалось: обе попытки нарушали правила.',
    ),
    'card_hooks': (
        'Теми для особистої розмови',
        'Topics for a personal chat',
        'Темы для личного разговора',
    ),
    'card_title': (
        'Картка гравця',
        'Player card',
        'Карточка игрока',
    ),
    'q_intro': (
        'Правил оцінки в завданні немає, тож ми вимірюємо самі. Еталон розмітив автор після прочитання діалогів, а правила і промпти доопрацьовувались на тих самих даних, тому оцінка на еталоні оптимістична.',
        'The task gives no scoring rules, so we measure ourselves. The reference labels were made by the author after reading the dialogs, and rules and prompts were refined on the same data, so reference scores are optimistic.',
        'Правил оценки в задании нет, поэтому мы измеряем сами. Эталон разметил автор после прочтения диалогов, а правила и промпты дорабатывались на тех же данных, поэтому оценка на эталоне оптимистична.',
    ),
    'q_refs_excluded': (
        'Виключено референсні діалоги з промпта (без витоку): {refs}',
        'Excluded reference dialogs from prompt (no leakage): {refs}',
        'Исключены референсные диалоги из промпта (без утечки): {refs}',
    ),
    'q_dialogs': (
        'Переписки: чи знайдено проблему правильної категорії',
        'Conversations: was the problem found in the right category',
        'Переписки: найдена ли проблема правильной категории',
    ),
    'q_layer': (
        'шар',
        'layer',
        'слой',
    ),
    'q_rules': (
        'Лише правила',
        'Rules only',
        'Только правила',
    ),
    'q_hybrid': (
        'Правила + LLM',
        'Rules + LLM',
        'Правила + LLM',
    ),
    'q_metrics': (
        ['шар', 'точність', 'повнота', 'F1', 'критичні знайдено'],
        ['layer', 'precision', 'recall', 'F1', 'criticals caught'],
        ['слой', 'точность', 'полнота', 'F1', 'критичные найдены'],
    ),
    'q_no_llm': (
        "Рядок «Правила + LLM» з'явиться після запуску `python analyze.py` з ключем LLM.",
        'The «Rules + LLM» row appears after running `python analyze.py` with an LLM key.',
        'Строка «Правила + LLM» появится после запуска `python analyze.py` с ключом LLM.',
    ),
    'q_misses': (
        'Що пропущено шаром правил',
        'What the rules layer missed',
        'Что пропущено слоем правил',
    ),
    'q_misses_cols': (
        ['діалог', 'очікувана проблема', 'що сказали правила', 'що додала LLM'],
        ['dialog', 'expected problem', 'rules said', 'LLM added'],
        ['диалог', 'ожидаемая проблема', 'что сказали правила', 'что добавила LLM'],
    ),
    'q_misses_note': (
        'Ці пропуски і є причина, чому потрібен LLM-шар: правила не бачать зациклення між відділами, загальні фрази замість відповіді та незнання умов.',
        'These misses are exactly why the LLM layer is needed: rules cannot see a player bounced between departments, generic phrases instead of an answer, or not knowing the terms.',
        'Эти пропуски и есть причина, почему нужен LLM-слой: правила не видят зацикливание между отделами, общие фразы вместо ответа и незнание условий.',
    ),
    'q_signals': (
        'Сигнали по гравцях без переписки (10 гравців)',
        'Signals for players with no conversation (10 players)',
        'Сигналы по игрокам без переписки (10 игроков)',
    ),
    'q_signals_cols': (
        ['гравець', 'очікувано', 'отримано', 'збіг'],
        ['player', 'expected', 'got', 'match'],
        ['игрок', 'ожидалось', 'получено', 'совпало'],
    ),
    'q_stress': (
        'Стрес-набір формулювань (частина патернів уже врахована у словниках)',
        'Stress phrase set (some patterns are already reflected in dictionaries)',
        'Стресс-набор формулировок (часть паттернов уже учтена в словарях)',
    ),
    'q_stress_cols': (
        ['тип', 'фраза', 'очікувалось', 'отримали', 'збіг'],
        ['type', 'phrase', 'expected', 'got', 'match'],
        ['тип', 'фраза', 'ожидалось', 'получено', 'совпало'],
    ),
    'q_stress_note': (
        'Стрес-набір перевіряє ключові фрази й заперечення, але через ітеративне доповнення словників не є повністю сліпим тестом; складні кейси залишаються для LLM та людини.',
        'The stress set checks key phrases and negations, though dictionary updates during iteration mean it is not a purely blind test; nuanced cases remain for the LLM and human review.',
        'Стресс-набор проверяет ключевые фразы и отрицания, но из-за доработки словарей не является полностью слепым тестом; сложные кейсы остаются для LLM и человека.',
    ),
    'q_yes': (
        'так',
        'yes',
        'да',
    ),
    'q_no': (
        'ні',
        'no',
        'нет',
    ),
    'kb_title': (
        'Факти про компанію, зібрані з переписок',
        'Company facts collected from the conversations',
        'Факты о компании, собранные из переписок',
    ),
    'kb_note': (
        'Регламенту в даних немає. Це лише те, що менеджери самі стверджують у діалогах (з номером діалогу). Відповіді LLM будуються тільки на цьому списку та на даних акаунта: усе інше вона не має права стверджувати.',
        'There is no regulation in the data. This is only what managers themselves state in the dialogs (with the dialog id). LLM replies are built only on this list and on account data: it may not claim anything else.',
        'Регламента в данных нет. Это лишь то, что менеджеры сами утверждают в диалогах (с номером диалога). Ответы LLM строятся только на этом списке и на данных аккаунта: всё остальное она не вправе утверждать.',
    ),
    'kb_conflicts': (
        'Суперечності в самих даних',
        'Contradictions in the data itself',
        'Противоречия в самих данных',
    ),
}


def tr(lang, key, **kw):
    v = S[key][_IDX[lang]]
    return v.format(**kw) if kw and isinstance(v, str) else v