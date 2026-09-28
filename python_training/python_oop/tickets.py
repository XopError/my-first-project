# Проект симуляции покупки билета с использованием ООП и лучших практик

# Вариант 7

from abc import ABC, abstractmethod
from typing import List

# Интерфейсы

class IReader(ABC):
    """Узкий интерфейс чтения ввода."""

    @abstractmethod
    def read_str(self, prompt: str) -> str:
        ...

    @abstractmethod
    def read_float(self, prompt: str) -> float:
        ...

    @abstractmethod
    def read_int(self, prompt: str) -> int:
        ...

class IWriter(ABC):
    """Узкий интерфейс вывода."""

    @abstractmethod
    def write_line(self, message: str) -> None:
        ...

class IValidator(ABC):
    """Узкий интерфейс валидатора одного значения."""

    @abstractmethod
    def validate(self, value: object) -> None:
        ...

class ICostSource(ABC):
    """Узкий интерфейс: только стоимость."""

    @abstractmethod
    def get_cost(self) -> float:
        ...

class IInfoSource(ABC):
    """Узкий интерфейс: только текстовое описание."""

    @abstractmethod
    def info(self) -> str:
        ...

class ITicket(ICostSource, IInfoSource):
    """Композитный интерфейс билета (множественное наследование)."""
    ...

class ITicketReceiver(ABC):
    """Узкий интерфейс: приём билетов."""

    @abstractmethod
    def add_ticket(self, ticket: ITicket) -> None:
        ...

class ITicketProvider(ABC):
    """Узкий интерфейс: выдача билетов."""

    @abstractmethod
    def get_tickets(self) -> List[ITicket]:
        ...

class ITicketFilter(ABC):
    """Узкий интерфейс: фильтрация билетов."""

    @abstractmethod
    def select(self, tickets: List[ITicket]) -> List[ITicket]:
        ...

class ITicketBuilder(ABC):
    """Интерфейс пошагового создания билета."""

    @abstractmethod
    def build(self) -> ITicket:
        ...

class IMenu(ABC):
    """Интерфейс пользовательского меню."""

    @abstractmethod
    def run(self) -> None:
        ...

# Ввод и Вывод

class ConsoleReader(IReader):
    """Чтение из консоли с защитой от неверного ввода."""

    def read_str(self, prompt: str) -> str:
        return input(prompt).strip()

    def read_float(self, prompt: str) -> float:
        while True:
            raw = input(prompt).strip()
            try:
                return float(raw)
            except ValueError:
                print("Ошибка: введите число.")

    def read_int(self, prompt: str) -> int:
        while True:
            raw = input(prompt).strip()
            try:
                return int(raw)
            except ValueError:
                print("Ошибка: введите целое число.")

class ConsoleWriter(IWriter):
    """Вывод сообщений в консоль."""

    def write_line(self, message: str) -> None:
        print(message)

# Валидаторы

class PositiveFloatValidator(IValidator):
    """Проверяет, что значение — положительное вещественное число."""

    def validate(self, value: object) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Значение должно быть вещественным числом.")
        if value <= 0:
            raise ValueError("Значение должно быть положительным вещественным числом.")

class PositiveIntValidator(IValidator):
    """Проверяет, что значение — положительное целое целое."""

    def validate(self, value: object) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Значение должно быть целым числом.")
        if value <= 0:
            raise ValueError("Значение должно быть положительным целым числом.")

class DurationValidator(IValidator):
    """Проверяет допустимость срока действия билета."""

    ALLOWED = {
        "1 день", "5 дней", "10 дней", "15 дней",
        "1 месяц", "3 месяца", "6 месяцев", "1 год",
    }

    def validate(self, value: object) -> None:
        if not isinstance(value, str):
            raise ValueError("Срок действия должен быть строкой.")
        normalized = value.strip().lower()
        if normalized not in self.ALLOWED:
            allowed = ", ".join(sorted(self.ALLOWED))
            raise ValueError(f"Недопустимый срок действия. Допустимо: {allowed}")

# Билеты

class BaseTicket(ITicket, ABC):
    """Общая часть билета: стоимость и валидация."""

    def __init__(self, cost: float, cost_validator: IValidator) -> None:
        cost_validator.validate(cost)
        self.__cost = float(cost)

    def get_cost(self) -> float:
        return self.__cost

    @property
    def cost(self) -> float:
        return self.__cost

    @abstractmethod
    def info(self) -> str:
        ...

    def __str__(self) -> str:
        return self.info()

class RidesTicket(BaseTicket):
    """Билет на фиксированное количество поездок."""

    def __init__(
        self,
        cost: float,
        rides: int,
        cost_validator: IValidator,
        rides_validator: IValidator,
    ) -> None:
        super().__init__(cost, cost_validator)
        rides_validator.validate(rides)
        self.__rides = rides

    @property
    def rides(self) -> int:
        return self.__rides

    def info(self) -> str:
        return f"Билет на {self.rides} поездок, стоимость: {self.cost:.2f} руб."

class UnlimitedTicket(BaseTicket):
    """Билет с безлимитным количеством поездок на ограниченный срок."""

    def __init__(
        self,
        cost: float,
        duration: str,
        cost_validator: IValidator,
        duration_validator: IValidator,
    ) -> None:
        super().__init__(cost, cost_validator)
        duration_validator.validate(duration)
        self.__duration = duration.strip().lower()

    @property
    def duration(self) -> str:
        return self.__duration

    def info(self) -> str:
        return (
            f"Билет на неограниченное количество поездок, "
            f"срок действия: {self.duration}; "
            f"стоимость: {self.cost:.2f} руб."
        )

# Хранилище и фильтр

class TicketStorage(ITicketReceiver, ITicketProvider):
    """Хранилище билетов (одно поле - один список)."""

    def __init__(self) -> None:
        self.__tickets: List[ITicket] = []

    def add_ticket(self, ticket: ITicket) -> None:
        if not isinstance(ticket, ITicket):
            raise TypeError("Можно добавлять только объекты ITicket.")
        self.__tickets.append(ticket)

    def get_tickets(self) -> List[ITicket]:
        return list(self.__tickets)

class CostFilter(ITicketFilter):
    """Фильтр билетов по максимальной стоимости."""

    def __init__(self, max_cost: float) -> None:
        self.__max_cost = max_cost

    @property
    def max_cost(self) -> float:
        return self.__max_cost

    def select(self, tickets: List[ITicket]) -> List[ITicket]:
        return [t for t in tickets if t.get_cost() < self.__max_cost]

# Построение билетов

class InteractiveTicketBuilder(ITicketBuilder):
    """
    Базовый класс для интерактивных построителей билетов.

    Содержит только вспомогательные методы чтения с валидацией.
    Наследники реализуют build().
    """

    def __init__(self, reader: IReader, writer: IWriter) -> None:
        self._reader = reader
        self._writer = writer

    def _read_validated_float(self, prompt: str, validator: IValidator) -> float:
        while True:
            try:
                value = self._reader.read_float(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_validated_int(self, prompt: str, validator: IValidator) -> int:
        while True:
            try:
                value = self._reader.read_int(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_validated_str(self, prompt: str, validator: IValidator) -> str:
        while True:
            try:
                value = self._reader.read_str(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

class RidesTicketBuilder(InteractiveTicketBuilder):
    """Интерактивное создание RidesTicket."""

    def __init__(
        self,
        reader: IReader,
        writer: IWriter,
        cost_validator: IValidator,
        rides_validator: IValidator,
    ) -> None:
        super().__init__(reader, writer)
        self.__cost_validator = cost_validator
        self.__rides_validator = rides_validator

    def build(self) -> ITicket:
        cost = self._read_validated_float(
            "Введите стоимость билета: ", self.__cost_validator
        )
        rides = self._read_validated_int(
            "Введите количество поездок: ", self.__rides_validator
        )
        return RidesTicket(cost, rides, self.__cost_validator, self.__rides_validator)

class UnlimitedTicketBuilder(InteractiveTicketBuilder):
    """Интерактивное создание UnlimitedTicket."""

    def __init__(
        self,
        reader: IReader,
        writer: IWriter,
        cost_validator: IValidator,
        duration_validator: IValidator,
    ) -> None:
        super().__init__(reader, writer)
        self.__cost_validator = cost_validator
        self.__duration_validator = duration_validator

    def build(self) -> ITicket:
        cost = self._read_validated_float(
            "Введите стоимость билета: ", self.__cost_validator
        )
        duration = self._read_validated_str(
            "Введите срок действия билета: ", self.__duration_validator
        )
        return UnlimitedTicket(
            cost, duration, self.__cost_validator, self.__duration_validator
        )

# Меню

class TicketMenu(IMenu):
    """Интерактивное меню для работы с билетами."""

    def __init__(
        self,
        reader: IReader,
        writer: IWriter,
        receiver: ITicketReceiver,
        provider: ITicketProvider,
        ticket_filter: ITicketFilter,
        rides_builder: ITicketBuilder,
        unlimited_builder: ITicketBuilder,
    ) -> None:
        self.__reader = reader
        self.__writer = writer
        self.__receiver = receiver
        self.__provider = provider
        self.__filter = ticket_filter
        self.__rides_builder = rides_builder
        self.__unlimited_builder = unlimited_builder

    def run(self) -> None:
        self.__input_tickets()
        self.__show_filtered()

    def __input_tickets(self) -> None:
        while True:
            self.__print_menu()
            choice = self.__reader.read_str("Ваш выбор: ").strip()

            if choice == "-1":
                self.__writer.write_line("Ввод завершён.")
                return
            if choice == "1":
                self.__add_ticket(self.__rides_builder)
            elif choice == "2":
                self.__add_ticket(self.__unlimited_builder)
            else:
                self.__writer.write_line("Неверный тип билета.")

    def __add_ticket(self, builder: ITicketBuilder) -> None:
        try:
            ticket = builder.build()
            self.__receiver.add_ticket(ticket)
            self.__writer.write_line("Билет добавлен.")
        except (ValueError, TypeError) as error:
            self.__writer.write_line(f"Ошибка: {error}")

    def __print_menu(self) -> None:
        self.__writer.write_line("")
        self.__writer.write_line("Тип билета:")
        self.__writer.write_line("1 - на фиксированное количество поездок")
        self.__writer.write_line("2 - безлимитный на срок")
        self.__writer.write_line("-1 - завершить ввод")

    def __show_filtered(self) -> None:
        self.__writer.write_line("")
        self.__writer.write_line("Билеты стоимостью меньше 300 руб.:")
        tickets = self.__filter.select(self.__provider.get_tickets())
        if not tickets:
            self.__writer.write_line("Нет подходящих билетов.")
            return
        for ticket in tickets:
            self.__writer.write_line(ticket.info())

# Композиционный корень

class Task: # для этого класса интерфейс не нужен
    """Точка входа: собирает все компоненты и запускает меню."""

    def __init__(self) -> None:
        reader: IReader = ConsoleReader()
        writer: IWriter = ConsoleWriter()

        cost_validator: IValidator = PositiveFloatValidator()
        rides_validator: IValidator = PositiveIntValidator()
        duration_validator: IValidator = DurationValidator()

        storage: TicketStorage = TicketStorage()
        ticket_filter: ITicketFilter = CostFilter(300)

        rides_builder: ITicketBuilder = RidesTicketBuilder(
            reader, writer, cost_validator, rides_validator
        )
        unlimited_builder: ITicketBuilder = UnlimitedTicketBuilder(
            reader, writer, cost_validator, duration_validator
        )

        self.__menu: IMenu = TicketMenu(
            reader,
            writer,
            storage,
            storage,
            ticket_filter,
            rides_builder,
            unlimited_builder,
        )

    def run(self) -> None:
        self.__menu.run()

if __name__ == "__main__":
    Task().run()
