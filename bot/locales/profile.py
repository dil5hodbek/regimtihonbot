"""Botning Telegram profilidagi tavsiflari va buyruqlar izohi (start bosilishidan oldin koʻrinadi)."""

PROFILE = {
    "uz": {
        "description": (
            "🎓 Registan oʻquv markazining rasmiy boti.\n\n"
            "Milliy sertifikat sinov imtihoniga roʻyxatdan oʻtish, arizani koʻrish va filiallar haqida maʼlumot olish xizmati."
        ),
        "short": "Registan oʻquv markazi — Milliy sertifikat sinov imtihoniga roʻyxatdan oʻtish.",
        "commands": {
            "start": "Botni boshlash",
            "restart": "Qaytadan boshlash",
            "cancel": "Amalni bekor qilish",
            "delete": "Maʼlumotlarimni oʻchirish",
            "help": "Yoʻriqnoma",
        },
    },
    "ru": {
        "description": (
            "🎓 Официальный бот учебного центра Registan.\n\n"
            "Регистрация на пробный экзамен Национального сертификата, просмотр заявки и информация о филиалах."
        ),
        "short": "Учебный центр Registan — регистрация на пробный экзамен Национального сертификата.",
        "commands": {
            "start": "Запустить бота",
            "restart": "Начать заново",
            "cancel": "Отменить действие",
            "delete": "Удалить мои данные",
            "help": "Инструкция",
        },
    },
}
