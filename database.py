import sqlite3


DB_NAME = "roblox.db"


# Номинации конкурса
nominations = [
    "Лучший мем года",
    "Лучший стример по Roblox",
    "Лучший новостной роблоксер",
    "Лучший роблоксер-косплеер",
    "Лучший аниматор по Roblox",
    "Лучший MM2-роблоксер",
    "Лучший монтажёр года",
    "Лучший адоптер года",
    "Лучший гайдер",
    "Самый запоминающийся скин",
    "Самый креативный автор",
    "Самый комфортный роблоксер"
]


# Участники каждой номинации
participants = {
    "Лучший мем года": [
        "САФЕНТЕРИЛ",
        "МАНИЧ",
        "МАТЬ || РОБЛОКСА",
        "КОШКОМАЛЬЧИК",
        "РАЙНИ"
    ],

    "Лучший стример по Roblox": [
        "ГРЕЙС",
        "СИНИЦА",
        "ЛАНВИ",
        "СЛОУПАНИК"
    ],

    "Лучший новостной роблоксер": [
        "ЮИКОС",
        "МАТЬ || РОБЛОКСА",
        "РЕКА",
        "СЕМЁН ЛОБАНОВ",
        "МОСТВАНТЕД"
    ],

    "Лучший роблоксер-косплеер": [
        "ШАРЛОТТА",
        "МАТЬ || РОБЛОКСА",
        "СЕМЁН ЛОБАНОВ",
        "СЛОУПАНИК"
    ],

    "Лучший аниматор по Roblox": [
        "МАНИЧ"
    ],

    "Лучший MM2-роблоксер": [
        "ГРЕЙС",
        "СИНИЦА",
        "ЖЕНЯ НИКИЛИСА"
    ],

    "Лучший монтажёр года": [
        "ГОЛДЕН",
        "ФРОЛОВ"
    ],

    "Лучший адоптер года": [
        "СОБАКЕН МИЛКИ",
        "ФРОЛОВ"
    ],

    "Лучший гайдер": [
        "САФЕНТЕРИЛ",
        "КОВБОЙ",
        "СОБАКЕН МИЛКИ",
        "ЖЕНЯ НИКИЛИСА",
        "ГАЙД ФИШ"
    ],

    "Самый запоминающийся скин": [
        "НЕРКА",
        "ВАНИЛЬКА",
        "ШАРЛОТТА",
        "САФЕНТЕРИЛ",
        "КОВБОЙ",
        "СОБАКЕН МИЛКИ",
        "ЖЕНЯ НИКИЛИСА",
        "ДОНАТЕР",
        "РЕКА",
        "КОШКОМАЛЬЧИК",
        "СЛОУПАНИК",
        "ХУССЕЙН"
    ],

    "Самый креативный автор": [
        "ДУОДЕВЕЛОПЕР",
        "СЕМЁН ЛОБАНОВ",
        "ХУССЕЙН"
    ],

    "Самый комфортный роблоксер": [
        "НЕРКА",
        "ЮИКОС",
        "СИНИЦА",
        "ФЛЁР",
        "СОБАКЕН МИЛКИ",
        "ЛАНВИ",
        "РЕКА",
        "КОШКОМАЛЬЧИК"
    ]
}


# Создание базы данных
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nominations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS participant_nominations (
            participant_id INTEGER,
            nomination_id INTEGER,
            UNIQUE(participant_id, nomination_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            nomination_id INTEGER,
            participant_id INTEGER,
            UNIQUE(user_id, nomination_id)
        )
    """)

    # Добавляем номинации
    for nomination in nominations:
        cursor.execute(
            "INSERT OR IGNORE INTO nominations (name) VALUES (?)",
            (nomination,)
        )

    # Добавляем участников и связываем их с номинациями
    for nomination, names in participants.items():

        cursor.execute(
            "SELECT id FROM nominations WHERE name = ?",
            (nomination,)
        )

        nomination_id = cursor.fetchone()[0]

        for name in names:

            cursor.execute(
                "INSERT OR IGNORE INTO participants (name) VALUES (?)",
                (name,)
            )

            cursor.execute(
                "SELECT id FROM participants WHERE name = ?",
                (name,)
            )

            participant_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT OR IGNORE INTO participant_nominations
                (participant_id, nomination_id)
                VALUES (?, ?)
            """, (participant_id, nomination_id))

    conn.commit()
    conn.close()


# Получение всех номинаций
def get_nominations():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM nominations")
    result = cursor.fetchall()

    conn.close()
    return result


# Получение участников выбранной номинации
def get_participants(nomination_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT participants.id, participants.name
        FROM participants
        JOIN participant_nominations
        ON participants.id = participant_nominations.participant_id
        WHERE participant_nominations.nomination_id = ?
    """, (nomination_id,))

    result = cursor.fetchall()

    conn.close()
    return result


# Проверка, голосовал ли пользователь
def has_voted(user_id, nomination_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM votes
        WHERE user_id = ? AND nomination_id = ?
    """, (user_id, nomination_id))

    result = cursor.fetchone()

    conn.close()
    return result is not None


# Сохранение голоса
def add_vote(user_id, nomination_id, participant_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT participant_id FROM participant_nominations
        WHERE participant_id = ? AND nomination_id = ?
    """, (participant_id, nomination_id))

    if cursor.fetchone() is None:
        conn.close()
        return False

    try:
        cursor.execute("""
            INSERT INTO votes (user_id, nomination_id, participant_id)
            VALUES (?, ?, ?)
        """, (user_id, nomination_id, participant_id))

        conn.commit()
        conn.close()
        return True

    except sqlite3.IntegrityError:
        conn.close()
        return False


# Подсчёт результатов
def get_results():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            nominations.name,
            participants.name,
            COUNT(votes.id)
        FROM participant_nominations
        JOIN nominations
        ON nominations.id = participant_nominations.nomination_id
        JOIN participants
        ON participants.id = participant_nominations.participant_id
        LEFT JOIN votes
        ON votes.participant_id = participants.id
        AND votes.nomination_id = nominations.id
        GROUP BY nominations.id, participants.id
        ORDER BY nominations.id, COUNT(votes.id) DESC
    """)

    result = cursor.fetchall()

    conn.close()
    return result