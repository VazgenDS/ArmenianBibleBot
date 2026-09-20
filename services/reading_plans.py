GOSPELS = [
    {
        "book_id": 40,
        "book_name": "Մատթեոս",
        "chapters": 28,
    },
    {
        "book_id": 41,
        "book_name": "Մարկոս",
        "chapters": 16,
    },
    {
        "book_id": 42,
        "book_name": "Ղուկաս",
        "chapters": 24,
    },
    {
        "book_id": 43,
        "book_name": "Հովհաննես",
        "chapters": 21,
    },
]


def build_gospels_30_days() -> list[list[dict]]:
    chapters: list[dict] = []

    for book in GOSPELS:
        for chapter in range(
            1,
            book["chapters"] + 1,
        ):
            chapters.append(
                {
                    "book_id": book["book_id"],
                    "book_name": book["book_name"],
                    "chapter": chapter,
                }
            )

    days = []

    for index in range(
        0,
        len(chapters),
        3,
    ):
        days.append(
            chapters[index:index + 3]
        )

    return days


def build_proverbs_31_days() -> list[list[dict]]:
    days: list[list[dict]] = []

    for chapter in range(1, 32):
        days.append(
            [
                {
                    "book_id": 20,
                    "book_name": "Առակաց",
                    "chapter": chapter,
                }
            ]
        )

    return days

def build_psalms_plan(
    total_days: int,
) -> list[list[dict]]:
    total_psalms = 150

    base_count = total_psalms // total_days
    extra_days = total_psalms % total_days

    days: list[list[dict]] = []

    current_psalm = 1

    for day_index in range(total_days):
        psalms_today = base_count

        if day_index < extra_days:
            psalms_today += 1

        readings: list[dict] = []

        for _ in range(psalms_today):
            readings.append(
                {
                    "book_id": 19,
                    "book_name": "Սաղմոս",
                    "chapter": current_psalm,
                }
            )

            current_psalm += 1

        days.append(readings)

    return days

NEW_TESTAMENT_BOOKS = [
    {
        "book_id": 40,
        "book_name": "Մատթեոս",
        "chapters": 28,
    },
    {
        "book_id": 41,
        "book_name": "Մարկոս",
        "chapters": 16,
    },
    {
        "book_id": 42,
        "book_name": "Ղուկաս",
        "chapters": 24,
    },
    {
        "book_id": 43,
        "book_name": "Հովհաննես",
        "chapters": 21,
    },
    {
        "book_id": 44,
        "book_name": "Գործք",
        "chapters": 28,
    },
    {
        "book_id": 45,
        "book_name": "Հռոմեացիներ",
        "chapters": 16,
    },
    {
        "book_id": 46,
        "book_name": "Ա Կորնթացիներ",
        "chapters": 16,
    },
    {
        "book_id": 47,
        "book_name": "Բ Կորնթացիներ",
        "chapters": 13,
    },
    {
        "book_id": 48,
        "book_name": "Գաղատացիներ",
        "chapters": 6,
    },
    {
        "book_id": 49,
        "book_name": "Եփեսացիներ",
        "chapters": 6,
    },
    {
        "book_id": 50,
        "book_name": "Փիլիպպեցիներ",
        "chapters": 4,
    },
    {
        "book_id": 51,
        "book_name": "Կողոսացիներ",
        "chapters": 4,
    },
    {
        "book_id": 52,
        "book_name": "Ա Թեսաղոնիկեցիներ",
        "chapters": 5,
    },
    {
        "book_id": 53,
        "book_name": "Բ Թեսաղոնիկեցիներ",
        "chapters": 3,
    },
    {
        "book_id": 54,
        "book_name": "Ա Տիմոթեոս",
        "chapters": 6,
    },
    {
        "book_id": 55,
        "book_name": "Բ Տիմոթեոս",
        "chapters": 4,
    },
    {
        "book_id": 56,
        "book_name": "Տիտոս",
        "chapters": 3,
    },
    {
        "book_id": 57,
        "book_name": "Փիլեմոն",
        "chapters": 1,
    },
    {
        "book_id": 58,
        "book_name": "Եբրայեցիներ",
        "chapters": 13,
    },
    {
        "book_id": 59,
        "book_name": "Հակոբոս",
        "chapters": 5,
    },
    {
        "book_id": 60,
        "book_name": "Ա Պետրոս",
        "chapters": 5,
    },
    {
        "book_id": 61,
        "book_name": "Բ Պետրոս",
        "chapters": 3,
    },
    {
        "book_id": 62,
        "book_name": "Ա Հովհաննես",
        "chapters": 5,
    },
    {
        "book_id": 63,
        "book_name": "Բ Հովհաննես",
        "chapters": 1,
    },
    {
        "book_id": 64,
        "book_name": "Գ Հովհաննես",
        "chapters": 1,
    },
    {
        "book_id": 65,
        "book_name": "Հուդա",
        "chapters": 1,
    },
    {
        "book_id": 66,
        "book_name": "Հայտնություն",
        "chapters": 22,
    },
]

def build_new_testament_90_days() -> list[list[dict]]:
    chapters: list[dict] = []

    for book in NEW_TESTAMENT_BOOKS:
        for chapter in range(
            1,
            book["chapters"] + 1,
        ):
            chapters.append(
                {
                    "book_id": book["book_id"],
                    "book_name": book["book_name"],
                    "chapter": chapter,
                }
            )

    total_days = 90
    total_chapters = len(chapters)

    base_count = total_chapters // total_days
    extra_days = total_chapters % total_days

    days: list[list[dict]] = []

    current_index = 0

    for day_index in range(total_days):
        chapters_today = base_count

        if day_index < extra_days:
            chapters_today += 1

        day_readings = chapters[
            current_index:
            current_index + chapters_today
        ]

        days.append(day_readings)

        current_index += chapters_today

    return days

BIBLE_BOOKS = [
    {"book_id": 1, "book_name": "Ծննդոց", "chapters": 50},
    {"book_id": 2, "book_name": "Ելից", "chapters": 40},
    {"book_id": 3, "book_name": "Ղևտական", "chapters": 27},
    {"book_id": 4, "book_name": "Թվոց", "chapters": 36},
    {"book_id": 5, "book_name": "Երկրորդ Օրինաց", "chapters": 34},
    {"book_id": 6, "book_name": "Հեսու", "chapters": 24},
    {"book_id": 7, "book_name": "Դատավորաց", "chapters": 21},
    {"book_id": 8, "book_name": "Հռութ", "chapters": 4},
    {"book_id": 9, "book_name": "Ա Թագավորաց", "chapters": 31},
    {"book_id": 10, "book_name": "Բ Թագավորաց", "chapters": 24},
    {"book_id": 11, "book_name": "Գ Թագավորաց", "chapters": 22},
    {"book_id": 12, "book_name": "Դ Թագավորաց", "chapters": 25},
    {"book_id": 13, "book_name": "Ա Մնացորդաց", "chapters": 29},
    {"book_id": 14, "book_name": "Բ Մնացորդաց", "chapters": 36},
    {"book_id": 15, "book_name": "Եզրաս", "chapters": 10},
    {"book_id": 16, "book_name": "Նեեմիա", "chapters": 13},
    {"book_id": 17, "book_name": "Եսթեր", "chapters": 10},
    {"book_id": 18, "book_name": "Հոբ", "chapters": 42},
    {"book_id": 19, "book_name": "Սաղմոս", "chapters": 150},
    {"book_id": 20, "book_name": "Առակաց", "chapters": 31},
    {"book_id": 21, "book_name": "Ժողովող", "chapters": 12},
    {"book_id": 22, "book_name": "Երգ Երգոց", "chapters": 8},
    {"book_id": 23, "book_name": "Եսայի", "chapters": 66},
    {"book_id": 24, "book_name": "Երեմիա", "chapters": 52},
    {"book_id": 25, "book_name": "Ողբ Երեմիայի", "chapters": 5},
    {"book_id": 26, "book_name": "Եզեկիել", "chapters": 48},
    {"book_id": 27, "book_name": "Դանիել", "chapters": 12},
    {"book_id": 28, "book_name": "Ովսե", "chapters": 14},
    {"book_id": 29, "book_name": "Հովել", "chapters": 3},
    {"book_id": 30, "book_name": "Ամովս", "chapters": 9},
    {"book_id": 31, "book_name": "Աբդիա", "chapters": 1},
    {"book_id": 32, "book_name": "Հովնան", "chapters": 4},
    {"book_id": 33, "book_name": "Միքիա", "chapters": 7},
    {"book_id": 34, "book_name": "Նավում", "chapters": 3},
    {"book_id": 35, "book_name": "Ամբակում", "chapters": 3},
    {"book_id": 36, "book_name": "Սոփոնիա", "chapters": 3},
    {"book_id": 37, "book_name": "Անգե", "chapters": 2},
    {"book_id": 38, "book_name": "Զաքարիա", "chapters": 14},
    {"book_id": 39, "book_name": "Մաղաքիա", "chapters": 4},
    {"book_id": 40, "book_name": "Մատթեոս", "chapters": 28},
    {"book_id": 41, "book_name": "Մարկոս", "chapters": 16},
    {"book_id": 42, "book_name": "Ղուկաս", "chapters": 24},
    {"book_id": 43, "book_name": "Հովհաննես", "chapters": 21},
    {"book_id": 44, "book_name": "Գործք", "chapters": 28},
    {"book_id": 45, "book_name": "Հռոմեացիներ", "chapters": 16},
    {"book_id": 46, "book_name": "Ա Կորնթացիներ", "chapters": 16},
    {"book_id": 47, "book_name": "Բ Կորնթացիներ", "chapters": 13},
    {"book_id": 48, "book_name": "Գաղատացիներ", "chapters": 6},
    {"book_id": 49, "book_name": "Եփեսացիներ", "chapters": 6},
    {"book_id": 50, "book_name": "Փիլիպպեցիներ", "chapters": 4},
    {"book_id": 51, "book_name": "Կողոսացիներ", "chapters": 4},
    {"book_id": 52, "book_name": "Ա Թեսաղոնիկեցիներ", "chapters": 5},
    {"book_id": 53, "book_name": "Բ Թեսաղոնիկեցիներ", "chapters": 3},
    {"book_id": 54, "book_name": "Ա Տիմոթեոս", "chapters": 6},
    {"book_id": 55, "book_name": "Բ Տիմոթեոս", "chapters": 4},
    {"book_id": 56, "book_name": "Տիտոս", "chapters": 3},
    {"book_id": 57, "book_name": "Փիլեմոն", "chapters": 1},
    {"book_id": 58, "book_name": "Եբրայեցիներ", "chapters": 13},
    {"book_id": 59, "book_name": "Հակոբոս", "chapters": 5},
    {"book_id": 60, "book_name": "Ա Պետրոս", "chapters": 5},
    {"book_id": 61, "book_name": "Բ Պետրոս", "chapters": 3},
    {"book_id": 62, "book_name": "Ա Հովհաննես", "chapters": 5},
    {"book_id": 63, "book_name": "Բ Հովհաննես", "chapters": 1},
    {"book_id": 64, "book_name": "Գ Հովհաննես", "chapters": 1},
    {"book_id": 65, "book_name": "Հուդա", "chapters": 1},
    {"book_id": 66, "book_name": "Հայտնություն", "chapters": 22},
]

def build_whole_bible_365_days() -> list[list[dict]]:
    chapters: list[dict] = []

    for book in BIBLE_BOOKS:
        for chapter in range(
            1,
            book["chapters"] + 1,
        ):
            chapters.append(
                {
                    "book_id": book["book_id"],
                    "book_name": book["book_name"],
                    "chapter": chapter,
                }
            )

    total_days = 365
    total_chapters = len(chapters)

    base_count = total_chapters // total_days
    extra_days = total_chapters % total_days

    days: list[list[dict]] = []

    current_index = 0

    for day_index in range(total_days):
        chapters_today = base_count

        if day_index < extra_days:
            chapters_today += 1

        day_readings = chapters[
            current_index:
            current_index + chapters_today
        ]

        days.append(day_readings)

        current_index += chapters_today

    return days

READING_PLANS = {
    "gospels_30": {
        "id": "gospels_30",
        "title": "✝️ Ավետարանները՝ 30 օրում",
        "description": (
            "30 օրում կկարդաս Մատթեոսի, "
            "Մարկոսի, Ղուկասի և Հովհաննեսի "
            "Ավետարանները։"
        ),
        "days": build_gospels_30_days(),
    },

    "proverbs_31": {
        "id": "proverbs_31",
        "title": "🧠 Առակները՝ 31 օրում",
        "description": (
            "31 օրում կկարդաս Առակաց գիրքը։ "
            "Ամեն օր՝ մեկ գլուխ։"
        ),
        "days": build_proverbs_31_days(),
    },

    "psalms_60": {
        "id": "psalms_60",
        "title": "🌿 Սաղմոսները՝ 60 օրում",
        "description": (
            "60 օրում կկարդաս բոլոր 150 Սաղմոսները։ "
            "Օրական միջինը՝ 2–3 Սաղմոս։"
        ),
        "days": build_psalms_plan(60),
    },

    "psalms_90": {
        "id": "psalms_90",
        "title": "🌿 Սաղմոսները՝ 90 օրում",
        "description": (
            "90 օրում կկարդաս բոլոր 150 Սաղմոսները։ "
            "Օրական միջինը՝ 1–2 Սաղմոս։"
        ),
        "days": build_psalms_plan(90),
    },

    "new_testament_90": {
        "id": "new_testament_90",
        "title": "📖 Նոր Կտակարանը՝ 90 օրում",
        "description": (
            "90 օրում կկարդաս ամբողջ Նոր Կտակարանը՝ "
            "Մատթեոսի Ավետարանից մինչև Հայտնություն։ "
            "Օրական միջինը՝ 2–3 գլուխ։"
        ),
        "days": build_new_testament_90_days(),
    },

    "whole_bible_365": {
        "id": "whole_bible_365",
        "title": "📚 Աստվածաշունչը՝ 365 օրում",
        "description": (
            "Մեկ տարվա ընթացքում կկարդաս ամբողջ "
            "Աստվածաշունչը՝ Ծննդոցից մինչև Հայտնություն։ "
            "Օրական միջինը՝ 3–4 գլուխ։"
        ),
        "days": build_whole_bible_365_days(),
    },
}


def get_reading_plan(
    plan_id: str,
) -> dict | None:
    return READING_PLANS.get(plan_id)