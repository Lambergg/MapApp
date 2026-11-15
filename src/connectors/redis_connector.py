import logging

import redis.asyncio as redis

logger = logging.getLogger("redis_connector")


class RedisManager:
    """
    Менеджер для асинхронного взаимодействия с Redis.

    Предоставляет методы подключения, чтения, записи и удаления данных.
    Используется для хранения сессий, токенов и кэширования.

    :param host: Адрес сервера Redis.
    :type host: str
    :param port: Порт Redis.
    :type port: int
    :param db: Номер базы данных (по умолчанию 0).
    :type db: int
    :param decode_responses: Декодировать ответы Redis (по умолчанию False).
    :type decode_responses: bool
    """

    def __init__(
        self, host: str, port: int, db: int = 0, decode_responses: bool = False
    ) -> None:
        self.host = host
        self.port = port
        self.redis = None
        self.db = db
        self.decode_responses = decode_responses

    async def connect(self) -> None:
        """
        Устанавливает соединение с Redis.
        """
        logger.info("Подключаюсь к Redis...")
        self.redis = redis.Redis(
            host=self.host,
            port=self.port,
            db=self.db,
            decode_responses=self.decode_responses,
        )
        await self.redis.ping()
        logger.info("Redis подключен")

    async def ping(self) -> bool:
        """
        Проверяет активность соединения с Redis.

        :return: True, если пинг успешен, иначе False.
        :rtype: bool
        """
        if self.redis is None:
            logger.error("Нет подключения")
            return False
        try:
            await self.redis.ping()
            logger.info("Пинг прошел успешно!")
            return True
        except Exception as e:
            logger.error(f"Ошибка при пинге {e}")
            return False

    async def set(
        self, key: str, value: str, expire: int | None = None
    ) -> None:
        """
        Сохраняет значение в Redis с опциональным временем жизни.

        :param key: Ключ для хранения.
        :type key: str
        :param value: Значение.
        :type value: str
        :param expire: Время жизни ключа в секундах. Если None — бессрочно.
        :type expire: int | None
        """
        if self.redis is None:
            raise RuntimeError("Redis не инициализирован. Вызовите connect().")

        if expire:
            await self.redis.set(key, value, ex=expire)
        else:
            await self.redis.set(key, value)
        logger.info(f"{key} и {value} сохранено в редис")

    async def get(self, key: str) -> str | None:
        """
        Получает значение по ключу из Redis.

        :param key: Ключ.
        :type key: str
        :return: Значение или None, если ключ не найден.
        :rtype: str | None
        """
        if self.redis is None:
            raise RuntimeError("Redis не инициализирован. Вызовите connect().")

        return await self.redis.get(key)

    async def delete(self, key: str) -> None:
        """
        Удаляет ключ из Redis.

        :param key: Ключ для удаления.
        :type key: str
        """
        if self.redis is None:
            raise RuntimeError("Redis не инициализирован. Вызовите connect().")

        await self.redis.delete(key)

    async def close(self) -> None:
        """
        Закрывает соединение с Redis.
        """
        if self.redis is not None:
            logger.info("Закрываем соединение с Redis")
            await self.redis.aclose()
            self.redis = None
            logger.info("Соединение с Redis закрыто")
        else:
            logger.warning("Попытка закрыть неинициализированное соединение.")
