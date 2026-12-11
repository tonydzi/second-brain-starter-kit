#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""brain_kit.py — «второй мозг за 20 минут» для ОДНОГО человека / a second brain for one person.

Заводит ЛИЧНЫЙ волт члена команды на ЕГО машине и ставит границу приватности
ПАПКАМИ (не frontmatter-полем). Почему папками — решено 2026-07-29, АК-47:
  * папку видно в проводнике без Obsidian и без знания markdown;
  * перенос = перетащить мышкой, откат = перетащить назад;
  * забыл поле в frontmatter -> заметка утекает (fail-open);
    забыл положить в 03-Shared -> заметка НЕ уедет (fail-closed);
  * граница синхронизации в Syncthing и так папочная — механизм совпадает с транспортом.

Три корзины (слова владельца, не техника):
  01-Private  🔴 только моё      — не уезжает никуда и никогда
  02-Team     🟡 шарю точечно    — уедет, только если владелец сам положит сюда
  03-Shared   🟢 общий волт      — едет в общий волт команды

The scaffold speaks one of two languages, chosen once at `init --lang {ru,en}`
(default `ru`) and recorded in `.brain-kit.json`. `check`, `fix` and `receipt`
read the language from that marker, so a vault of either language needs no flag.
A vault with no recorded language keeps behaving as `ru`.

Команды:
  init    --person <имя> --root <папка> [--lang {ru,en}]
                                          создать волт (идемпотентно, ничего не затирает)
  check   --root <папка>                  структура цела? граница на месте? (exit 0/2)
  receipt --root <папка> [--out f.md]     КВИТАНЦИЯ: только счётчики и даты, НИ ОДНОГО
                                          имени файла и ни строчки содержимого
  fix     --root <папка> [--person <имя>] ВОССТАНОВИТЬ границу и пропавшие папки
                                          (строки в .stignore только дописывает)
  --self-test                             регрессия (16 проверок)

Zero-knowledge: наружу (в общий чат / хабу / оператору) уходит ТОЛЬКО квитанция.
Секреты и пароли в волт не кладём — им дом в secrets-store.

Паспорт детали: 00-System\\Brain-Kit-README.md
"""
import io, json, os, re, sys, argparse, datetime

for _s in (sys.stdout, sys.stderr):        # cp1251-консоль -> кириллица не роняет запуск
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

VERSION = "1.0"
MARKER = ".brain-kit.json"
ORIGINALS = "_originals"
DEFAULT_LANG = "ru"

# --- названия, которые зависят от языка волта ---------------------------------
NAMES_RU = dict(identity="00-Про-меня", readme="README-ЧИТАЙ-МЕНЯ.md",
                note="_ЧТО-СЮДА.md", about="про-меня.md", privacy="карта-приватности.md")
NAMES_EN = dict(identity="00-About-me", readme="README-READ-ME.md",
                note="_WHAT-GOES-HERE.md", about="about-me.md", privacy="privacy-map.md")

# (папка, эмодзи, короткое имя, что сюда класть)
BASKETS_RU = [
    ("01-Private", "🔴", "только моё",
     "Всё, что не должно уехать никуда: здоровье, деньги, семья, личные мысли.\n"
     "Эта папка не синхронизируется. Даже если волт когда-нибудь расшарят — она останется тут."),
    ("02-Team", "🟡", "шарю точечно",
     "То, чем ты готова поделиться с командой ИМЕННО СЕЙЧАС и осознанно.\n"
     "Claude может предложить «давай положим сюда» — но кладёшь только ты."),
    ("03-Shared", "🟢", "общий волт",
     "Рабочее и полезное всем: инструкции, находки, решения по общим проектам.\n"
     "Уезжает в общий волт команды."),
]
BASKETS_EN = [
    ("01-Private", "🔴", "only mine",
     "Anything that must never leave this machine: health, money, family, private thoughts.\n"
     "This folder is not synced. Even if the vault is shared one day, it stays here."),
    ("02-Team", "🟡", "share by choice",
     "What you want to share with the team right now, on purpose.\n"
     'Claude may suggest "put this here" — but only you put it there.'),
    ("03-Shared", "🟢", "team vault",
     "Work that helps everyone: instructions, findings, decisions on shared projects.\n"
     "It goes to the team vault."),
]

README_RU = """# Твой второй мозг — читай меня первой

Привет, {person}. Это твоя личная папка знаний. Она живёт **на твоём компьютере**.

## Три корзины — вся приватность целиком

| Папка | Что это | Кто увидит |
|---|---|---|
| `01-Private` | 🔴 только моё | **никто**, кроме тебя |
| `02-Team` | 🟡 шарю точечно | команда — но только то, что ты сюда сама положила |
| `03-Shared` | 🟢 общий волт | команда, это общая рабочая база |

**Как поделиться заметкой?** Перетащи файл мышкой в `02-Team` или `03-Shared`.
**Как забрать назад?** Перетащи обратно в `01-Private`.
Всё. Больше знать нечего.

**Правило при сомнении:** не уверена — оставляй в `01-Private`. Поделиться можно завтра,
забрать обратно уже уехавшее — нельзя.

## Что ещё лежит рядом

- `00-Про-меня` — кто ты, как ты работаешь, как любишь получать ответы. Это то,
  из-за чего твой Claude отвечает тебе, а не «вообще кому-то».
- `_originals` — сырые оригиналы того, что импортировали (письма, переписки).

## Чего тут НЕ будет

- Паролей и секретов — им место в защищённом хранилище, не в заметках.
- оператор сюда не смотрит. Наружу уходит только квитанция: «столько-то заметок,
  последняя такого-то числа». Ни одного названия файла, ни одной строчки текста.

---
_Заведено {date} · brain_kit v{version}_
"""

README_EN = """# Your second brain — read me first

Hello, {person}. This is your personal knowledge folder. It lives **on your own computer**.

## Three baskets — that is the whole privacy model

| Folder | What it is | Who sees it |
|---|---|---|
| `01-Private` | 🔴 only mine | **nobody** but you |
| `02-Team` | 🟡 share by choice | the team — but only what you put here yourself |
| `03-Shared` | 🟢 team vault | the team, this is the shared work base |

**How do I share a note?** Drag the file into `02-Team` or `03-Shared`.
**How do I take it back?** Drag it back into `01-Private`.
That is all. There is nothing else to know.

**When in doubt:** leave it in `01-Private`. You can share tomorrow,
but you cannot take back what has already left.

## What else sits next to it

- `00-About-me` — who you are, how you work, how you like answers. This is what makes
  your Claude answer you instead of "someone in general".
- `_originals` — the raw originals of whatever was imported (mail, chats).

## What will NOT be here

- Passwords and secrets — their home is a vault, not a note.
- nobody watches this folder. Only a receipt leaves: "this many notes,
  last one on this date". Not one file name, not one line of text.

---
_Created {date} · brain_kit v{version}_
"""

BASKET_NOTE_RU = """# {emoji} {short}

{what}

---
Папка-корзина, brain_kit v{version}. Переносить заметки сюда и отсюда — мышкой.
"""
BASKET_NOTE_EN = """# {emoji} {short}

{what}

---
Basket folder, brain_kit v{version}. Move notes in and out with the mouse.
"""

IDENTITY_SEED_RU = """---
type: person-profile
owner: {person}
created: {date}
basket: private
---

# Про меня — {person}

> Это черновик. Твой Claude дополняет его сам, когда ты что-то про себя рассказываешь.

## Кто я
- Роли (работа / семья / проекты):

## Как я работаю
- Инструменты, которыми пользуюсь каждый день:
- Ритм дня (когда я в рабочем режиме):
- Что меня бесит в работе:
- Что мне помогает:

## Как со мной разговаривать
- Длина ответов (коротко / подробно):
- Язык:
- Тон:

## Где что лежит
- Почта:
- Мессенджеры:
- Соцсети:
- Файлы и облака:

## Чего я хочу от своего Claude в первую очередь
-
"""

IDENTITY_SEED_EN = """---
type: person-profile
owner: {person}
created: {date}
basket: private
---

# About me — {person}

> This is a draft. Your Claude fills it in as you tell it things about yourself.

## Who I am
- Roles (work / family / projects):

## How I work
- Tools I use every day:
- Shape of my day (when I am in work mode):
- What annoys me at work:
- What helps me:

## How to talk to me
- Answer length (short / detailed):
- Language:
- Tone:

## Where things live
- Mail:
- Messengers:
- Social:
- Files and clouds:

## What I want from my Claude first
-
"""

PRIVACY_MAP_RU = """---
type: privacy-map
owner: {person}
created: {date}
basket: private
---

# Моя карта приватности

Живой документ: меняется, когда меняется решение владельца. Решает **только {person}**.

| Тема | Корзина | Решено |
|---|---|---|
| Рабочие задачи и проекты | 🟢 03-Shared | {date} |
| Мои заметки про то, как я работаю | 🟡 02-Team | {date} |
| Здоровье, деньги, семья, документы | 🔴 01-Private | {date} |
| Личные переписки | 🔴 01-Private | {date} |

Дефолт для всего, чего нет в таблице: 🔴 01-Private.
"""

PRIVACY_MAP_EN = """---
type: privacy-map
owner: {person}
created: {date}
basket: private
---

# My privacy map

A living document: it changes when the owner changes their mind. Only **{person}** decides.

| Topic | Basket | Decided |
|---|---|---|
| Work tasks and projects | 🟢 03-Shared | {date} |
| My notes on how I work | 🟡 02-Team | {date} |
| Health, money, family, documents | 🔴 01-Private | {date} |
| Private conversations | 🔴 01-Private | {date} |

Default for anything not in the table: 🔴 01-Private.
"""

# Syncthing-игнор: даже если волт когда-нибудь расшарят целиком, приватное не уедет.
STIGNORE_RU = """// brain_kit: граница приватности. Не удалять.
// Приватная и точечная корзины не уезжают по синку НИКОГДА.
01-Private
02-Team
00-Про-меня
_originals
.brain-kit.json
"""
STIGNORE_EN = """// brain_kit: privacy boundary. Do not delete.
// The private and team baskets never leave by sync, ever.
01-Private
02-Team
00-About-me
_originals
.brain-kit.json
"""

MSG = {
    "ru": dict(vault="Волт: %s", owner="Владелец: %s",
               created="Создано файлов: %d, уже было (не тронуто): %d",
               lang_kept="Язык волта остаётся %s (записан в %s); просили %s — папок не добавляю.",
               no_vault="НЕТ ВОЛТА: %s — сначала init",
               restored="ГРАНИЦА ВОССТАНОВЛЕНА, дописано в .stignore: %s",
               boundary_ok="ГРАНИЦА: и так на месте, дописывать нечего",
               no_marker="нет %s — это не brain_kit-волт",
               no_basket="нет корзины %s", no_file="нет %s",
               hole="граница дырявая: %s не исключён в .stignore",
               problem="ПРОБЛЕМА: %s",
               verdict="--- brain_kit check: %s -> %s", ok="ГОДЕН", broken="ЧИНИТЬ",
               r_title="# Квитанция мозга — %s", r_asof="_на %s · только числа, без содержимого_",
               r_head="| Корзина | Заметок | Последняя запись |",
               r_row="| %s %s (`%s`) | %d | %s |",
               r_ident="| 📇 про меня (`%s`) | %d | %s |",
               r_total="| **всего** | **%d** | |",
               r_created="Волт заведён: %s · brain_kit v%s",
               r_quote1="> Ни одного названия файла и ни строчки текста в этой квитанции нет —",
               r_quote2="> так устроен генератор, а не так договорились.",
               r_out="Квитанция -> %s", err_marker="ERR: %s не найден — сначала init"),
    "en": dict(vault="Vault: %s", owner="Owner: %s",
               created="Files created: %d, already there (left untouched): %d",
               lang_kept="The vault language stays %s (recorded in %s); you asked for %s — no extra folders.",
               no_vault="NO VAULT: %s — run init first",
               restored="BOUNDARY RESTORED, appended to .stignore: %s",
               boundary_ok="BOUNDARY: already in place, nothing to add",
               no_marker="no %s — this is not a brain_kit vault",
               no_basket="missing basket %s", no_file="missing %s",
               hole="boundary has a hole: %s is not excluded in .stignore",
               problem="PROBLEM: %s",
               verdict="--- brain_kit check: %s -> %s", ok="OK", broken="FIX",
               r_title="# Brain receipt — %s", r_asof="_as of %s · numbers only, no content_",
               r_head="| Basket | Notes | Last write |",
               r_row="| %s %s (`%s`) | %d | %s |",
               r_ident="| 📇 about me (`%s`) | %d | %s |",
               r_total="| **total** | **%d** | |",
               r_created="Vault created: %s · brain_kit v%s",
               r_quote1="> This receipt has no file name and no line of text —",
               r_quote2="> that is how the generator is built, not a promise.",
               r_out="Receipt -> %s", err_marker="ERR: %s not found — run init first"),
}


def _active_rules(text):
    """Действующие строки .stignore. Комментарий и совпадение подстрокой правилом не считаются."""
    return {ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("//")}


LANGS = {
    "ru": dict(names=NAMES_RU, baskets=BASKETS_RU, readme=README_RU, note=BASKET_NOTE_RU,
               seed=IDENTITY_SEED_RU, map=PRIVACY_MAP_RU, stignore=STIGNORE_RU,
               boundary=sorted(_active_rules(STIGNORE_RU)), msg=MSG["ru"]),
    "en": dict(names=NAMES_EN, baskets=BASKETS_EN, readme=README_EN, note=BASKET_NOTE_EN,
               seed=IDENTITY_SEED_EN, map=PRIVACY_MAP_EN, stignore=STIGNORE_EN,
               boundary=sorted(_active_rules(STIGNORE_EN)), msg=MSG["en"]),
}


def _now():
    return datetime.datetime.now().strftime("%Y-%m-%d")


def _read_marker(root):
    try:
        return json.load(io.open(os.path.join(root, MARKER), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _lang(root):
    """Язык волта берём из маркера; волт без записи языка ведёт себя как ru."""
    lang = _read_marker(root).get("lang")
    return lang if lang in LANGS else DEFAULT_LANG


def _write(path, text, force=False):
    """Пишем только если файла нет — init обязан быть идемпотентным и не затирать живое."""
    if os.path.exists(path) and not force:
        return False
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True


def cmd_init(root, person, lang=DEFAULT_LANG):
    requested = lang if lang in LANGS else DEFAULT_LANG
    if os.path.exists(os.path.join(root, MARKER)):
        # Язык выбирается один раз, при создании волта. Второго набора папок быть не
        # должно, поэтому --lang на существующем волте не действует.
        lang = _lang(root)
        if lang != requested:
            print(MSG[lang]["lang_kept"] % (lang, MARKER, requested))
    else:
        lang = requested
    L = LANGS[lang]
    msg, names, baskets = L["msg"], L["names"], L["baskets"]

    created, skipped = [], []
    os.makedirs(root, exist_ok=True)
    for name, emoji, short, what in baskets:
        d = os.path.join(root, name)
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, names["note"])
        (created if _write(p, L["note"].format(
            emoji=emoji, short=short, what=what, version=VERSION)) else skipped).append(p)
    for d in (names["identity"], ORIGINALS):
        os.makedirs(os.path.join(root, d), exist_ok=True)

    files = [
        (os.path.join(root, names["readme"]),
         L["readme"].format(person=person, date=_now(), version=VERSION)),
        (os.path.join(root, names["identity"], names["about"]),
         L["seed"].format(person=person, date=_now())),
        (os.path.join(root, names["identity"], names["privacy"]),
         L["map"].format(person=person, date=_now())),
        (os.path.join(root, ".stignore"), L["stignore"]),
    ]
    for p, text in files:
        (created if _write(p, text) else skipped).append(p)

    _write(os.path.join(root, MARKER), json.dumps(
        {"person": person, "created": _now(), "version": VERSION, "lang": lang,
         "baskets": [b[0] for b in baskets]}, ensure_ascii=False, indent=1))
    print(msg["vault"] % root)
    print(msg["owner"] % person)
    print(msg["created"] % (len(created), len(skipped)))
    for p in created:
        print("  + %s" % os.path.relpath(p, root))
    return 0


def cmd_fix(root, person):
    """Чинит ГРАНИЦУ, не трогая содержимое волта.

    Зачем отдельная команда: init намеренно ничего не перезаписывает (идемпотентность),
    поэтому сломанную границу он оставлял сломанной. Найдено 2026-07-29 на живом пилоте:
    убрали строку 01-Private из .stignore -> check краснеет, а починить нечем; повторный
    init отвечает «уже было (не тронуто)» и уходит. Для не-технаря это тупик: инструмент
    говорит «ЧИНИТЬ» и не чинит.

    Правило безопасности: строки только ДОБАВЛЯЕМ. Чужие строки в .stignore не наши,
    удалять их нельзя — человек мог закрыть что-то ещё. Язык берём из маркера, чтобы
    английский волт починился английскими именами.
    """
    lang = _lang(root)
    L, msg = LANGS[lang], LANGS[lang]["msg"]
    person = _read_marker(root).get("person") or person
    if not os.path.exists(root):
        print(msg["no_vault"] % root); return 2
    cmd_init(root, person, lang)                 # вернёт на место пропавшие папки и файлы
    st = os.path.join(root, ".stignore")
    text = io.open(st, encoding="utf-8", errors="replace").read() if os.path.exists(st) else ""
    active = _active_rules(text)
    added = [m for m in L["boundary"] if m not in active]
    if added:
        if text and not text.endswith("\n"):
            text += "\n"
        text += "".join(m + "\n" for m in added)
        with io.open(st, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(msg["restored"] % ", ".join(added))
    else:
        print(msg["boundary_ok"])
    return cmd_check(root)


def _stat_dir(root, sub, note_name):
    """-> (сколько заметок, самая свежая дата). Только числа: имён не собираем."""
    n, newest = 0, None
    d = os.path.join(root, sub)
    for dirpath, dirs, names in os.walk(d):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for name in names:
            if not name.lower().endswith(".md") or name.startswith(note_name):
                continue
            n += 1
            ts = os.path.getmtime(os.path.join(dirpath, name))
            newest = ts if newest is None or ts > newest else newest
    date = datetime.datetime.fromtimestamp(newest).strftime("%Y-%m-%d") if newest else "—"
    return n, date


def cmd_check(root):
    """exit 0 = комплект цел; 2 = чего-то нет (тогда печатаем ЧЕГО именно)."""
    lang = _lang(root)
    L, msg, names = LANGS[lang], LANGS[lang]["msg"], LANGS[lang]["names"]
    problems = []
    if not os.path.exists(os.path.join(root, MARKER)):
        problems.append(msg["no_marker"] % MARKER)
    for name, _, _, _ in L["baskets"]:
        if not os.path.isdir(os.path.join(root, name)):
            problems.append(msg["no_basket"] % name)
    for f in (names["readme"], ".stignore"):
        if not os.path.exists(os.path.join(root, f)):
            problems.append(msg["no_file"] % f)
    st = os.path.join(root, ".stignore")
    if os.path.exists(st):
        text = io.open(st, encoding="utf-8", errors="replace").read()
        active = _active_rules(text)
        for must in L["boundary"]:
            if must not in active:
                problems.append(msg["hole"] % must)
    for p in problems:
        print(msg["problem"] % p)
    print(msg["verdict"] % (root, msg["ok"] if not problems else msg["broken"]))
    return 0 if not problems else 2


def cmd_receipt(root, out=None):
    """Квитанция мозга: только счётчики и даты. Имён файлов и содержимого тут нет
    ПО УСТРОЙСТВУ — _stat_dir возвращает число и дату, названия не собираются вовсе."""
    lang = _lang(root)
    L, msg, names = LANGS[lang], LANGS[lang]["msg"], LANGS[lang]["names"]
    if not os.path.exists(os.path.join(root, MARKER)):
        print(msg["err_marker"] % MARKER)
        return 2
    meta = _read_marker(root)
    rows = [(name, emoji, short) + _stat_dir(root, name, names["note"])
            for name, emoji, short, _ in L["baskets"]]
    ident_n, ident_d = _stat_dir(root, names["identity"], names["note"])
    total = sum(r[3] for r in rows) + ident_n

    lines = [msg["r_title"] % meta.get("person", "?"),
             "", msg["r_asof"] % _now(), "", msg["r_head"], "|---|---|---|"]
    for name, emoji, short, n, d in rows:
        lines.append(msg["r_row"] % (emoji, short, name, n, d))
    lines += [msg["r_ident"] % (names["identity"], ident_n, ident_d),
              msg["r_total"] % total, "",
              msg["r_created"] % (meta.get("created", "?"), VERSION),
              "", msg["r_quote1"], msg["r_quote2"]]
    text = "\n".join(lines) + "\n"
    if out:
        _write(out, text, force=True)
        print(msg["r_out"] % out)
    print(text)
    return 0


def _self_test():
    """Тест обязан КРАСНЕТЬ на сломанном комплекте — иначе он не тест."""
    import tempfile, shutil
    bad = 0
    tmp = tempfile.mkdtemp(prefix="brainkit-test-")
    try:
        root = os.path.join(tmp, "Vault")
        cmd_init(root, "Тестовый Человек")

        for name, _, _, _ in LANGS["ru"]["baskets"]:                      # 1-3
            if not os.path.isdir(os.path.join(root, name)):
                print("  MISS: не создана корзина %s" % name); bad += 1
        if cmd_check(root) != 0:                                          # 4
            print("  MISS: check не принял свежесозданный волт"); bad += 1

        seed = os.path.join(root, "01-Private", "тайное-имя-файла.md")     # 5
        io.open(seed, "w", encoding="utf-8").write("# секрет\nтекст который нельзя показывать\n")
        n, _ = _stat_dir(root, "01-Private", NAMES_RU["note"])
        if n != 1:
            print("  MISS: счётчик приватной корзины = %d, ждали 1" % n); bad += 1

        buf = io.StringIO(); real = sys.stdout; sys.stdout = buf          # 6-7
        cmd_receipt(root); sys.stdout = real
        r = buf.getvalue()
        if "тайное-имя-файла" in r:
            print("  LEAK: квитанция показала имя файла"); bad += 1
        if "нельзя показывать" in r:
            print("  LEAK: квитанция показала содержимое"); bad += 1

        before = io.open(seed, encoding="utf-8").read()                   # 8
        cmd_init(root, "Тестовый Человек")
        if io.open(seed, encoding="utf-8").read() != before:
            print("  MISS: повторный init затёр живой файл"); bad += 1

        st = io.open(os.path.join(root, ".stignore"), encoding="utf-8").read()  # 9-10
        for must in ("01-Private", "02-Team"):
            if must not in st:
                print("  MISS: %s не закрыт в .stignore" % must); bad += 1

        # --- ЛОМАЕМ НАРОЧНО: тест обязан покраснеть
        os.remove(os.path.join(root, ".stignore"))                        # 11
        if cmd_check(root) == 0:
            print("  BLIND: check не заметил пропажу .stignore"); bad += 1
        _write(os.path.join(root, ".stignore"), "// пусто\n", force=True) # 12
        if cmd_check(root) == 0:
            print("  BLIND: check не заметил дырявую границу"); bad += 1
        shutil.rmtree(os.path.join(root, "02-Team"))                      # 13
        if cmd_check(root) == 0:
            print("  BLIND: check не заметил пропажу корзины"); bad += 1

        # 14-16 — починка. Ломаем границу так, как её сломает живой человек: правкой
        # .stignore руками. Своя строка человека обязана пережить починку.
        _write(os.path.join(root, ".stignore"),
               "\n".join(["// brain_kit", "02-Team", "00-Про-меня", "моя-своя-строка", ""]),
               force=True)
        if cmd_check(root) == 0:
            print("  BLIND: check не заметил дырявую границу (перед fix)"); bad += 1
        cmd_fix(root, "Тестовый Человек")
        if cmd_check(root) != 0:
            print("  MISS: fix не вернул границу на место"); bad += 1
        st = io.open(os.path.join(root, ".stignore"), encoding="utf-8").read()
        if "моя-своя-строка" not in st:
            print("  DAMAGE: fix съел чужую строку в .stignore"); bad += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SELF-TEST: %s (%d проблем)" % ("PASS" if not bad else "FAIL", bad))
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(prog="brain_kit.py", add_help=True)
    ap.add_argument("cmd", nargs="?", choices=["init", "check", "receipt", "fix"])
    ap.add_argument("--person", default="Владелец")
    ap.add_argument("--root")
    ap.add_argument("--out")
    ap.add_argument("--lang", choices=sorted(LANGS), default=DEFAULT_LANG,
                    help="vault language at init, recorded in %s (default: ru)" % MARKER)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv[1:])
    if a.self_test:
        return _self_test()
    if not a.cmd or not a.root:
        ap.print_help(); print("\n" + __doc__); return 2
    if a.cmd == "init":
        return cmd_init(a.root, a.person, a.lang)
    if a.cmd == "check":
        return cmd_check(a.root)
    if a.cmd == "fix":
        return cmd_fix(a.root, a.person)
    return cmd_receipt(a.root, a.out)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
