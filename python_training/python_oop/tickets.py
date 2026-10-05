# Проект симуляции покупки билета с использованием ООП и лучших практик

# Вариант 7

from abc import ABC, abstractmethod
from typing import List

# Интерфейсы ввода / вывода

class IStringReader(ABC):
    @abstractmethod
    def read(self, prompt: str) -> str: ...

class IIntReader(ABC):
    @abstractmethod
    def read(self, prompt: str) -> int: ...

class IFloatReader(ABC):
    @abstractmethod
    def read(self, prompt: str) -> float: ...

class IWriter(ABC):
    """Узкий интерфейс вывода."""
    @abstractmethod
    def write_line(self, message: str) -> None: ...

class IValidator(ABC):
    """Узкий интерфейс валидатора одного значения."""

    @abstractmethod
    def validate(self, value: object) -> None: ...

# Интерфейсы билетов

class ITicketVisitor(ABC):
    """Посетитель, который умеет выдавать текстовое представление билета."""

    @abstractmethod
    def visit_rides(self, ticket: "RidesTicket") -> str: ...

    @abstractmethod
    def visit_unlimited(self, ticket: "UnlimitedTicket") -> str: ...

class ICostSource(ABC):
    """Узкий интерфейс: только стоимость."""

    @abstractmethod
    def get_cost(self) -> float: ...

class ITicket(ICostSource):
    """Узкий интерфейс билета: стоимость + возможность принять визитёра."""

    @abstractmethod
    def accept(self, visitor: ITicketVisitor) -> str: ...

class ITicketReceiver(ABC):
    """Узкий интерфейс: приём билетов."""

    @abstractmethod
    def add_ticket(self, ticket: ITicket) -> None: ...

class ITicketProvider(ABC):
    """Узкий интерфейс: выдача билетов."""

    @abstractmethod
    def get_tickets(self) -> List[ITicket]: ...

class ITicketFilter(ABC):
    """Узкий интерфейс: фильтрация билетов."""

    @abstractmethod
    def select(self, tickets: List[ITicket]) -> List[ITicket]: ...

class ITicketBuilder(ABC):
    """Интерфейс пошагового создания билета."""

    @abstractmethod
    def build(self) -> ITicket: ...

# Читатели и Писатели

class ConsoleStringReader(IStringReader):
    def read(self, prompt: str) -> str:
        return input(prompt).strip()

class ConsoleIntReader(IIntReader):
    def read(self, prompt: str) -> int:
        while True:
            raw = input(prompt).strip()
            try:
                return int(raw)
            except ValueError:
                print("Ошибка: введите целое число.")

class ConsoleFloatReader(IFloatReader):
    def read(self, prompt: str) -> float:
        while True:
            raw = input(prompt).strip()
            try:
                return float(raw)
            except ValueError:
                print("Ошибка: введите вещественное число.")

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
    """Общая часть билета: только стоимость."""

    def __init__(self, cost: float, cost_validator: IValidator) -> None:
        cost_validator.validate(cost)
        self.__cost = float(cost)

    def get_cost(self) -> float:
        return self.__cost

    @property
    def cost(self) -> float:
        return self.__cost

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

    def accept(self, visitor: ITicketVisitor) -> str:
        return visitor.visit_rides(self)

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

    def accept(self, visitor: ITicketVisitor) -> str:
        return visitor.visit_unlimited(self)

# Визитёры (информация о билете)

class TextTicketFormatter(ITicketVisitor):
    """Стандартное текстовое представление."""

    def visit_rides(self, ticket: RidesTicket) -> str:
        return f"Билет на {ticket.rides} поездок, стоимость: {ticket.cost:.2f} руб."

    def visit_unlimited(self, ticket: UnlimitedTicket) -> str:
        return (
            f"Билет на неограниченное количество поездок, "
            f"срок действия: {ticket.duration}; "
            f"стоимость: {ticket.cost:.2f} руб."
        )

class ShortTicketFormatter(ITicketVisitor):
    """Альтернативное короткое представление."""

    def visit_rides(self, ticket: RidesTicket) -> str:
        return f"[{ticket.rides} поездок] {ticket.cost:.2f} руб."

    def visit_unlimited(self, ticket: UnlimitedTicket) -> str:
        return f"[{ticket.duration}] {ticket.cost:.2f} руб."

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

# ==================== Построители билетов ====================

class BaseTicketBuilder(ITicketBuilder, ABC):
    """Общая вспомогательная логика построителей: чтение с валидацией."""

    def __init__(self, writer: IWriter) -> None:
        self._writer = writer

    def _read_float(self, reader: IFloatReader, prompt: str, validator: IValidator) -> float:
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_int(self, reader: IIntReader, prompt: str, validator: IValidator) -> int:
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_str(self, reader: IStringReader, prompt: str, validator: IValidator) -> str:
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

class RidesTicketBuilder(BaseTicketBuilder):
    """Интерактивное создание RidesTicket."""

    def __init__(
        self,
        float_reader: IFloatReader,
        int_reader: IIntReader,
        writer: IWriter,
        cost_validator: IValidator,
        rides_validator: IValidator,
    ) -> None:
        super().__init__(writer)
        self.__float_reader = float_reader
        self.__int_reader = int_reader
        self.__cost_validator = cost_validator
        self.__rides_validator = rides_validator

    def build(self) -> ITicket:
        cost = self._read_float(
            self.__float_reader, "Введите стоимость билета: ", self.__cost_validator
        )
        rides = self._read_int(
            self.__int_reader, "Введите количество поездок: ", self.__rides_validator
        )
        return RidesTicket(cost, rides, self.__cost_validator, self.__rides_validator)

class UnlimitedTicketBuilder(BaseTicketBuilder):
    """Интерактивное создание UnlimitedTicket."""

    def __init__(
        self,
        float_reader: IFloatReader,
        string_reader: IStringReader,
        writer: IWriter,
        cost_validator: IValidator,
        duration_validator: IValidator,
    ) -> None:
        super().__init__(writer)
        self.__float_reader = float_reader
        self.__string_reader = string_reader
        self.__cost_validator = cost_validator
        self.__duration_validator = duration_validator

    def build(self) -> ITicket:
        cost = self._read_float(
            self.__float_reader, "Введите стоимость билета: ", self.__cost_validator
        )
        duration = self._read_str(
            self.__string_reader,
            "Введите срок действия билета: ",
            self.__duration_validator,
        )
        return UnlimitedTicket(
            cost, duration, self.__cost_validator, self.__duration_validator
        )

# Компоненты меню

class IMenuPrinter(ABC):
    @abstractmethod
    def print_menu(self) -> None: ...

class MenuPrinter(IMenuPrinter):
    """Печатает меню."""

    def __init__(self, writer: IWriter) -> None:
        self.__writer = writer

    def print_menu(self) -> None:
        self.__writer.write_line("")
        self.__writer.write_line("Тип билета:")
        self.__writer.write_line("1 - на фиксированное количество поездок")
        self.__writer.write_line("2 - безлимитный на ограниченный срок")
        self.__writer.write_line("-1 - завершить ввод")

class ITicketAdder(ABC):
    @abstractmethod
    def add(self, builder: ITicketBuilder) -> None: ...

class TicketAdder(ITicketAdder):
    """Строит билет через builder и кладёт его в хранилище."""

    def __init__(self, receiver: ITicketReceiver, writer: IWriter) -> None:
        self.__receiver = receiver
        self.__writer = writer

    def add(self, builder: ITicketBuilder) -> None:
        try:
            ticket = builder.build()
            self.__receiver.add_ticket(ticket)
            self.__writer.write_line("Билет добавлен.")
        except (ValueError, TypeError) as error:
            self.__writer.write_line(f"Ошибка: {error}")

class ITicketShower(ABC):
    @abstractmethod
    def show(self) -> None: ...

class TicketShower(ITicketShower):
    """Фильтрует и печатает билеты, используя переданный визитёр."""

    def __init__(
        self,
        provider: ITicketProvider,
        ticket_filter: ITicketFilter,
        visitor: ITicketVisitor,
        writer: IWriter,
    ) -> None:
        self.__provider = provider
        self.__filter = ticket_filter
        self.__visitor = visitor
        self.__writer = writer

    def show(self) -> None:
        self.__writer.write_line("")
        self.__writer.write_line("Билеты стоимостью меньше 300 руб.:")
        tickets = self.__filter.select(self.__provider.get_tickets())
        if not tickets:
            self.__writer.write_line("Нет подходящих билетов.")
            return
        for ticket in tickets:
            self.__writer.write_line(ticket.accept(self.__visitor))

# Меню (только оркестрация)

class TicketMenu:
    """Связывает компоненты: печать, чтение, добавление, показ."""

    def __init__(
        self,
        choice_reader: IStringReader,
        writer: IWriter,
        printer: IMenuPrinter,
        adder: ITicketAdder,
        shower: ITicketShower,
        rides_builder: ITicketBuilder,
        unlimited_builder: ITicketBuilder,
    ) -> None:
        self.__choice_reader = choice_reader
        self.__writer = writer
        self.__printer = printer
        self.__adder = adder
        self.__shower = shower
        self.__rides_builder = rides_builder
        self.__unlimited_builder = unlimited_builder

    def run(self) -> None:
        self.__input_loop()
        self.__shower.show()

    def __input_loop(self) -> None:
        while True:
            self.__printer.print_menu()
            choice = self.__choice_reader.read("Ваш выбор: ")

            if choice == "-1":
                self.__writer.write_line("Ввод завершён.")
                return
            if choice == "1":
                self.__adder.add(self.__rides_builder)
            elif choice == "2":
                self.__adder.add(self.__unlimited_builder)
            else:
                self.__writer.write_line("Неверный тип билета.")

# Композиционный корень

class Task: # для этого класса интерфейс не нужен
    """Точка входа: собирает все зависимости и запускает меню."""

    def __init__(self) -> None:
        writer: IWriter = ConsoleWriter()
        string_reader: IStringReader = ConsoleStringReader()
        int_reader: IIntReader = ConsoleIntReader()
        float_reader: IFloatReader = ConsoleFloatReader()

        cost_validator: IValidator = PositiveFloatValidator()
        rides_validator: IValidator = PositiveIntValidator()
        duration_validator: IValidator = DurationValidator()

        storage: TicketStorage = TicketStorage()
        ticket_filter: ITicketFilter = CostFilter(300)
        visitor: ITicketVisitor = TextTicketFormatter()

        rides_builder: ITicketBuilder = RidesTicketBuilder(
            float_reader, int_reader, writer, cost_validator, rides_validator
        )
        unlimited_builder: ITicketBuilder = UnlimitedTicketBuilder(
            float_reader, string_reader, writer, cost_validator, duration_validator
        )

        printer: IMenuPrinter = MenuPrinter(writer)
        adder: ITicketAdder = TicketAdder(storage, writer)
        shower: ITicketShower = TicketShower(storage, ticket_filter, visitor, writer)

        self.__menu = TicketMenu(
            string_reader, writer, printer, adder, shower,
            rides_builder, unlimited_builder,
        )

    def run(self) -> None:
        self.__menu.run()

if __name__ == "__main__":
    Task().run()
