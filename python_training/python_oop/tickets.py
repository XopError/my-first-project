# A project to simulate ticket purchase using OOP and best practices

# Option 7

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Union
import copy
import json
import sys
import datetime
from rich.console import Console

# Input / Output interfaces

class IStringReader(ABC):
    """Narrow string reading interface."""

    @abstractmethod
    def read(self, prompt: str) -> str:
        """Read a line of text from the input source.

        :param prompt: Text shown to the user before reading.
        :return: The entered string.
        :note: Implementations may return the string without the trailing newline.
        """
        ...

class IIntReader(ABC):
    """Narrow integer reading interface."""

    @abstractmethod
    def read(self, prompt: str) -> int:
        """Read an integer from the input source.

        :param prompt: Text shown to the user before reading.
        :return: The parsed integer.
        :raises ValueError: If the input cannot be parsed as an integer.
        :note: Implementations may retry on invalid input instead of raising.
        """
        ...

class IFloatReader(ABC):
    """Narrow float reading interface."""

    @abstractmethod
    def read(self, prompt: str) -> float:
        """Read a float from the input source.

        :param prompt: Text shown to the user before reading.
        :return: The parsed float.
        :raises ValueError: If the input cannot be parsed as a float.
        :note: Implementations may retry on invalid input instead of raising.
        """
        ...

class IWriter(ABC):
    """Narrow writing interface."""

    @abstractmethod
    def write_line(self, message: str, color_name: str = "") -> None:
        """Write a single line of text, optionally with a background color.

        :param message: Text to write.
        :param color_name: Background color name (e.g., 'red', 'green').
        :return: None.
        """
        ...

class IOutputImplementor(ABC):
    """Output implementation interface (Bridge pattern)."""

    @abstractmethod
    def print_line(self, text: str, color_name: str = "") -> None:
        ...

class BWConsoleOutput(IOutputImplementor):
    """Black and white console output."""

    def print_line(self, text: str, color_name: str = "") -> None:
        print(text)

class ColorConsoleOutput(IOutputImplementor):
    """Colored console output using the rich library."""

    def __init__(self):
        self.console = Console()

    def print_line(self, text: str, color_name: str = "") -> None:
        if color_name:
            self.console.print(text, style=f"стиль {color_name}")
        else:
            self.console.print(text)

class WriterAdapter(IWriter):
    """Adapter that bridges IOutputImplementor to the IWriter interface (Adapter Pattern)."""

    def __init__(self, implementor: IOutputImplementor):
        self.__implementor = implementor

    def write_line(self, message: str, color_name: str = "") -> None:
        self.__implementor.print_line(message, color_name)

class Color:
    """Flyweight object representing a color (Flyweight Pattern)."""

    def __init__(self, name: str):
        self.name = name

class ColorFactory:
    """Flyweight factory that caches and reuses Color objects."""

    _colors: Dict[str, Color] = {}
    _allowed = {"red", "green", "blue", "yellow", "magenta", "cyan", "white"}

    @classmethod
    def get_color(cls, name: str) -> Optional[Color]:
        if name not in cls._allowed:
            return None
        if name not in cls._colors:
            cls._colors[name] = Color(name)
        return cls._colors[name]

class IValidator(ABC):
    """Narrow validating interface for one value."""

    @abstractmethod
    def validate(self, value: object) -> None:
        """Validate a value and raise if it is not acceptable.

        :param value: The value to validate.
        :return: None.
        :raises ValueError: If the value does not satisfy the contract.
        """
        ...

# Ticket interfaces

class ITicketVisitor(ABC):
    """Visitor producing a textual representation of a ticket."""

    @abstractmethod
    def visit_rides(self, ticket: "RidesTicket") -> str:
        """Return a text representation of a rides ticket.

        :param ticket: The rides ticket to format.
        :return: Formatted text.
        """
        ...

    @abstractmethod
    def visit_unlimited(self, ticket: "UnlimitedTicket") -> str:
        """Return a text representation of an unlimited ticket.

        :param ticket: The unlimited ticket to format.
        :return: Formatted text.
        """
        ...

class ICostSource(ABC):
    """Narrow interface exposing only the cost."""

    @abstractmethod
    def get_cost(self) -> float:
        """Return the cost.

        :return: The cost as a float.
        """
        ...

class ITicket(ICostSource):
    """Narrow ticket interface: cost plus visitor acceptance and cloning."""

    color: Optional['Color']    # Добавлено для поддержки паттерна Приспособленец (Flyweight)

    @abstractmethod
    def accept(self, visitor: ITicketVisitor) -> str:
        """Let a visitor produce a textual representation of this ticket.

        :param visitor: The visitor to dispatch to.
        :return: The formatted text.
        """
        ...

    @abstractmethod
    def clone(self) -> "ITicket":
        """Prototype: return a copy of the ticket.

        Pattern: Prototype. Allows creating a new ticket based on an existing
        one without knowing its concrete class.
        """
        ...

class ITicketReceiver(ABC):
    """Narrow interface for accepting tickets."""

    @abstractmethod
    def add_ticket(self, ticket: ITicket) -> None:
        """Add a ticket to the receiver.

        :param ticket: The ticket to add.
        :return: None.
        :raises TypeError: If the value is not an ITicket.
        """
        ...

class ITicketProvider(ABC):
    """Narrow interface for exposing tickets."""

    @abstractmethod
    def get_tickets(self) -> List[ITicket]:
        """Return all stored tickets.

        :return: A list of tickets.
        :note: The returned list should be independent from internal storage.
        """
        ...

class ITicketFilter(ABC):
    """Narrow interface for filtering tickets."""

    @abstractmethod
    def select(self, tickets: List[ITicket]) -> List[ITicket]:
        """Return a filtered sub-list of tickets.

        :param tickets: Input list.
        :return: A new list with selected tickets.
        """
        ...

class ITicketBuilder(ABC):
    """Interface for step-by-step ticket construction."""

    @abstractmethod
    def build(self) -> ITicket:
        """Build and return a ticket.

        :return: A ready-to-use ticket.
        :raises ValueError: On invalid user input.
        :raises TypeError: On wrong value types.
        """
        ...

class ITicketFactory(ABC):
    """Abstract Factory for creating a family of tickets.

    Pattern: Abstract Factory. New ticket types are added by extending this
    interface and the concrete factory, without changing menu code.
    """

    @abstractmethod
    def create_rides_ticket(self, cost: float, rides: int) -> ITicket:
        """Create a ticket with a fixed number of rides."""
        ...

    @abstractmethod
    def create_unlimited_ticket(self, cost: float, duration: str) -> ITicket:
        """Create an unlimited ticket with a duration."""
        ...

# Readers

class ConsoleStringReader(IStringReader):
    """Reads a string from the console."""

    def read(self, prompt: str) -> str:
        """Read a stripped line from stdin.

        :param prompt: Prompt shown to the user.
        :return: The stripped input.
        :note: Whitespace on both ends is removed.
        """
        return input(prompt).strip()

class ConsoleIntReader(IIntReader):
    """Reads an integer from the console with retry on invalid input."""

    def read(self, prompt: str) -> int:
        """Read an integer, repeating the prompt until valid.

        :param prompt: Prompt shown to the user.
        :return: The parsed integer.
        :note: Never raises on invalid input; the user is asked again.
        """
        while True:
            raw = input(prompt).strip()
            try:
                return int(raw)
            except ValueError:
                print("Ошибка: введите целое число.")

class ConsoleFloatReader(IFloatReader):
    """Reads a float from the console with retry on invalid input."""

    def read(self, prompt: str) -> float:
        """Read a float, repeating the prompt until valid.

        :param prompt: Prompt shown to the user.
        :return: The parsed float.
        :note: Never raises on invalid input; the user is asked again.
        """
        while True:
            raw = input(prompt).strip()
            try:
                return float(raw)
            except ValueError:
                print("Ошибка: введите вещественное число.")

# Validators

class PositiveFloatValidator(IValidator):
    """Validates that a value is a positive float."""

    def validate(self, value: object) -> None:
        """Ensure the value is a strictly positive number.

        :param value: Value to validate.
        :return: None.
        :raises ValueError: If the value is not a number or is not positive.
        :note: Booleans are rejected even though they are ints in Python.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Значение должно быть вещественным числом.")
        if value <= 0:
            raise ValueError("Значение должно быть положительным вещественным числом.")

class PositiveIntValidator(IValidator):
    """Validates that a value is a positive integer."""

    def validate(self, value: object) -> None:
        """Ensure the value is a strictly positive integer.

        :param value: Value to validate.
        :return: None.
        :raises ValueError: If the value is not an int or is not positive.
        :note: Booleans are rejected.
        """
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Значение должно быть целым числом.")
        if value <= 0:
            raise ValueError("Значение должно быть положительным целым числом.")

class DurationValidator(IValidator):
    """Validates the allowed duration strings of unlimited tickets."""

    ALLOWED = {
        "1 день", "5 дней", "10 дней", "15 дней",
        "1 месяц", "3 месяца", "6 месяцев", "1 год",
    }

    def validate(self, value: object) -> None:
        """Ensure the value is one of the allowed durations.

        :param value: Value to validate.
        :return: None.
        :raises ValueError: If the value is not a string or not in ALLOWED.
        :note: Comparison is case-insensitive and ignores surrounding spaces.
        """
        if not isinstance(value, str):
            raise ValueError("Срок действия должен быть строкой.")
        normalized = value.strip().lower()
        if normalized not in self.ALLOWED:
            allowed = ", ".join(sorted(self.ALLOWED))
            raise ValueError(f"Недопустимый срок действия. Допустимо: {allowed}")

# Tickets and Factory

class BaseTicket(ITicket, ABC):
    """Common part of a ticket: cost and cloning."""

    def __init__(self, cost: float, cost_validator: IValidator) -> None:
        """Store the cost after validation.

        :param cost: Ticket cost.
        :param cost_validator: Validator applied to the cost.
        :return: None.
        :raises ValueError: If the cost is not accepted by the validator.
        """
        cost_validator.validate(cost)
        self.__cost = float(cost)
        self.color: Optional[Color] = None  # Для Flyweight паттерна

    def get_cost(self) -> float:
        """Return the ticket cost.

        :return: Cost as a float.
        """
        return self.__cost

    @property
    def cost(self) -> float:
        """Return the ticket cost as a read-only property.

        :return: Cost as a float.
        """
        return self.__cost

    def clone(self) -> "ITicket":
        """Prototype: return a deep copy of this ticket.

        Pattern: Prototype. The copied object is independent from the original.
        """
        return copy.deepcopy(self)

class RidesTicket(BaseTicket):
    """Ticket with a fixed number of rides."""

    def __init__(
        self,
        cost: float,
        rides: int,
        cost_validator: IValidator,
        rides_validator: IValidator,
    ) -> None:
        """Create a rides ticket.

        :param cost: Ticket cost.
        :param rides: Number of rides.
        :param cost_validator: Validator applied to the cost.
        :param rides_validator: Validator applied to the number of rides.
        :return: None.
        :raises ValueError: If either value is rejected by its validator.
        """
        super().__init__(cost, cost_validator)
        rides_validator.validate(rides)
        self.__rides = rides

    @property
    def rides(self) -> int:
        """Return the number of rides.

        :return: Number of rides.
        """
        return self.__rides

    def accept(self, visitor: ITicketVisitor) -> str:
        """Dispatch to the rides-specific visitor method.

        :param visitor: The visitor.
        :return: Formatted text.
        """
        return visitor.visit_rides(self)

class UnlimitedTicket(BaseTicket):
    """Ticket with unlimited rides limited by a duration."""

    def __init__(
        self,
        cost: float,
        duration: str,
        cost_validator: IValidator,
        duration_validator: IValidator,
    ) -> None:
        """Create an unlimited ticket.

        :param cost: Ticket cost.
        :param duration: Duration string, e.g. "1 день".
        :param cost_validator: Validator applied to the cost.
        :param duration_validator: Validator applied to the duration.
        :return: None.
        :raises ValueError: If either value is rejected by its validator.
        :note: The duration is stored lower-cased and stripped.
        """
        super().__init__(cost, cost_validator)
        duration_validator.validate(duration)
        self.__duration = duration.strip().lower()

    @property
    def duration(self) -> str:
        """Return the normalized duration string.

        :return: Normalized duration.
        """
        return self.__duration

    def accept(self, visitor: ITicketVisitor) -> str:
        """Dispatch to the unlimited-specific visitor method.

        :param visitor: The visitor.
        :return: Formatted text.
        """
        return visitor.visit_unlimited(self)

class TicketGroup(ITicket):
    """Composite pattern: A folder that can contain tickets and other folders (Composite Pattern)."""

    def __init__(self, name: str, color: Optional[Color] = None):
        self.name = name
        self.children: List[ITicket] = []
        self.color = color

    def add(self, ticket: ITicket) -> None:
        """Add a child entity to the group."""
        self.children.append(ticket)

    def remove(self, ticket: ITicket) -> None:
        """Remove a child entity from the group."""
        self.children.remove(ticket)

    def get_cost(self) -> float:
        """Return the total cost of all children."""
        return sum(t.get_cost() for t in self.children)

    def accept(self, visitor: ITicketVisitor) -> str:
        """Format the group and its children."""
        prefix = f"[{self.color.name.upper()}] " if self.color else ""
        res = [f"{prefix} Группа: {self.name}"]
        for c in self.children:
            # Вывод дочерних элементов с отступом
            res.append("  " + c.accept(visitor).replace('\n', '\n  '))
        return "\n".join(res)

    def clone(self) -> ITicket:
        """Deep clone the group and all its children."""
        new_group = TicketGroup(self.name, self.color)
        new_group.children = [c.clone() for c in self.children]
        return new_group

class ProtectedTicketProxy(ITicket):
    """Proxy pattern: Protects an entity from modification and deletion."""

    def __init__(self, ticket: ITicket):
        self._ticket = ticket
        self.color = getattr(ticket, 'color', None)

    def get_cost(self) -> float:
        return self._ticket.get_cost()

    def accept(self, visitor: ITicketVisitor) -> str:
        return "[PROTECTED] " + self._ticket.accept(visitor)

    def clone(self) -> ITicket:
        """Block modification (cloning is used for editing)."""
        raise PermissionError("Невозможно изменить защищенный [PROTECTED] объект.")

class ValidatedTicketFactory(ITicketFactory):
    """Concrete Abstract Factory creating validated tickets.

    Pattern: Abstract Factory. Encapsulates creation of the two ticket types.
    """

    def __init__(
        self,
        cost_validator: IValidator,
        rides_validator: IValidator,
        duration_validator: IValidator,
    ) -> None:
        self.__cost_validator = cost_validator
        self.__rides_validator = rides_validator
        self.__duration_validator = duration_validator

    def create_rides_ticket(self, cost: float, rides: int) -> ITicket:
        return RidesTicket(cost, rides, self.__cost_validator, self.__rides_validator)

    def create_unlimited_ticket(self, cost: float, duration: str) -> ITicket:
        return UnlimitedTicket(cost, duration, self.__cost_validator, self.__duration_validator)

# Visitors

class TextTicketFormatter(ITicketVisitor):
    """Default text representation of tickets."""

    def visit_rides(self, ticket: RidesTicket) -> str:
        """Format a rides ticket as full text.

        :param ticket: The rides ticket.
        :return: Formatted string.
        """
        return f"Билет на {ticket.rides} поездок, стоимость: {ticket.cost:.2f} руб."

    def visit_unlimited(self, ticket: UnlimitedTicket) -> str:
        """Format an unlimited ticket as full text.

        :param ticket: The unlimited ticket.
        :return: Formatted string.
        """
        return (
            f"Билет на неограниченное количество поездок, "
            f"срок действия: {ticket.duration}; "
            f"стоимость: {ticket.cost:.2f} руб."
        )

class ShortTicketFormatter(ITicketVisitor):
    """Short text representation of tickets."""

    def visit_rides(self, ticket: RidesTicket) -> str:
        """Format a rides ticket briefly.

        :param ticket: The rides ticket.
        :return: Short formatted string.
        """
        return f"[{ticket.rides} поездок] {ticket.cost:.2f} руб."

    def visit_unlimited(self, ticket: UnlimitedTicket) -> str:
        """Format an unlimited ticket briefly.

        :param ticket: The unlimited ticket.
        :return: Short formatted string.
        """
        return f"[{ticket.duration}] {ticket.cost:.2f} руб."

# Storages and Filter

class TicketStorage(ITicketReceiver, ITicketProvider):
    """In-memory storage of tickets."""

    def __init__(self) -> None:
        """Initialize an empty storage.

        :return: None.
        """
        self.__tickets: List[ITicket] = []

    def add_ticket(self, ticket: ITicket) -> None:
        """Append a ticket to the storage.

        :param ticket: The ticket to add.
        :return: None.
        :raises TypeError: If the argument is not an ITicket.
        """
        if not isinstance(ticket, ITicket):
            raise TypeError("Можно добавлять только объекты ITicket.")
        self.__tickets.append(ticket)

    def get_tickets(self) -> List[ITicket]:
        """Return a shallow copy of the stored tickets.

        :return: A new list of tickets.
        """
        return list(self.__tickets)

    def remove_ticket(self, index: int) -> None:
        """Remove a ticket by index, preventing deletion of protected entities."""
        if 0 <= index < len(self.__tickets):
            ticket = self.__tickets[index]
            if isinstance(ticket, ProtectedTicketProxy):
                raise PermissionError("Невозможно удалить защищенный [PROTECTED] объект.")
            self.__tickets.pop(index)

class CostFilter(ITicketFilter):
    """Keeps tickets cheaper than a given limit."""

    def __init__(self, max_cost: float) -> None:
        """Store the upper bound.

        :param max_cost: Exclusive maximum cost.
        :return: None.
        """
        self.__max_cost = max_cost

    @property
    def max_cost(self) -> float:
        """Return the configured upper bound.

        :return: The upper bound.
        """
        return self.__max_cost

    def select(self, tickets: List[ITicket]) -> List[ITicket]:
        """Return tickets with cost strictly less than the limit.

        :param tickets: Input list.
        :return: A new list with matching tickets.
        :note: The comparison is strict (<).
        """
        return [t for t in tickets if t.get_cost() < self.__max_cost]

class JsonTicketStorage(TicketStorage):
    """JSON storage with lazy file initialization.

    Pattern: Lazy initialization. The file is opened only on the first read or
    write operation and stays open until close() is called explicitly.
    """

    def __init__(
        self,
        path: str,
        factory: ITicketFactory,
        create_new: bool = False,
    ) -> None:
        super().__init__()
        self.__path = path
        self.__factory = factory
        self.__create_new = create_new
        self.__file: Optional[Any] = None
        self.__loaded = False
        self.__tickets: List[ITicket] = []

    def _ensure_open(self) -> None:
        if self.__file is not None: return
        mode = "w+" if self.__create_new else "r+"
        try:
            self.__file = open(self.__path, mode, encoding="utf-8")
        except FileNotFoundError:
            self.__file = open(self.__path, "w+", encoding="utf-8")
        self.__create_new = False

    def _ensure_loaded(self) -> None:
        self._ensure_open()
        if self.__loaded: return
        assert self.__file is not None
        self.__file.seek(0)
        raw = self.__file.read().strip()
        if raw:
            data = json.loads(raw)
            self.__tickets = [self.__from_dict(item) for item in data]
        else: self.__tickets = []
        self.__loaded = True

    def add_ticket(self, ticket: ITicket) -> None:
        if not isinstance(ticket, ITicket):
            raise TypeError("Можно добавлять только объекты ITicket.")
        self._ensure_loaded()
        self.__tickets.append(ticket)
        self.__save()

    def remove_ticket(self, index: int) -> None:
        self._ensure_loaded()
        if 0 <= index < len(self.__tickets):
            ticket = self.__tickets[index]
            if isinstance(ticket, ProtectedTicketProxy):
                raise PermissionError("Невозможно удалить защищенный [PROTECTED] объект.")
            self.__tickets.pop(index)
            self.__save()

    def get_tickets(self) -> List[ITicket]:
        self._ensure_loaded()
        return list(self.__tickets)

    def __save(self) -> None:
        self._ensure_open()
        assert self.__file is not None
        self.__file.seek(0)
        self.__file.truncate()
        json.dump(
            [self.__to_dict(ticket) for ticket in self.__tickets],
            self.__file,
            ensure_ascii=False,
            indent=2,
        )
        self.__file.flush()

    def __to_dict(self, ticket: ITicket) -> Dict[str, Any]:
        if isinstance(ticket, RidesTicket):
            return {"type": "rides", "cost": ticket.cost, "rides": ticket.rides}
        if isinstance(ticket, UnlimitedTicket):
            return {
                "type": "unlimited",
                "cost": ticket.cost,
                "duration": ticket.duration,
            }
        raise TypeError("Неизвестный тип билета.")

    def __from_dict(self, data: Dict[str, Any]) -> ITicket:
        if data["type"] == "rides":
            return self.__factory.create_rides_ticket(
                float(data["cost"]), int(data["rides"])
            )
        if data["type"] == "unlimited":
            return self.__factory.create_unlimited_ticket(
                float(data["cost"]), str(data["duration"])
            )
        raise ValueError("Неизвестный тип билета в файле.")

    def close(self) -> None:
        """Explicitly close the JSON file."""
        if self.__file is not None:
            self.__file.close()
            self.__file = None

class LoggingStorageDecorator(ITicketReceiver, ITicketProvider):
    """Decorator that adds logging to storage operations (Decorator Pattern)."""

    def __init__(self, storage: Any, log_file: str, is_json: bool = False):
        self.__storage = storage
        self.__log_file = log_file
        self.__is_json = is_json

    def __log(self, action: str, details: str = "") -> None:
        entry = {
            "time": datetime.datetime.now().isoformat(),
            "action": action,
            "details": details
        }
        with open(self.__log_file, "a", encoding="utf-8") as f:
            if self.__is_json:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            else:
                f.write(f"[{entry['time']}] {action} {details}\n")

    def add_ticket(self, ticket: ITicket) -> None:
        self.__log("ADD_TICKET", f"cost={ticket.get_cost()}")
        self.__storage.add_ticket(ticket)

    def get_tickets(self) -> List[ITicket]:
        self.__log("GET_TICKETS")
        return self.__storage.get_tickets()

    def remove_ticket(self, index: int) -> None:
        self.__log("REMOVE_TICKET", f"index={index}")
        if hasattr(self.__storage, "remove_ticket"):
            self.__storage.remove_ticket(index)

    def close(self) -> None:
        self.__log("CLOSE_STORAGE")
        if hasattr(self.__storage, "close"):
            self.__storage.close()

class StorageLauncher:
    """Chooses storage mode before the main menu.

    Pattern: Lazy initialization is delegated to JsonTicketStorage: the file
    is not opened until the first storage operation.
    """

    def __init__(
        self,
        reader: IStringReader,
        writer: IWriter,
        factory: ITicketFactory,
    ) -> None:
        self.__reader = reader
        self.__writer = writer
        self.__factory = factory

    def choose(self) -> TicketStorage:
        self.__writer.write_line("Режим БД:")
        self.__writer.write_line("1 - создать новую БД (JSON-файл)")
        self.__writer.write_line("2 - открыть старую БД (JSON-файл)")
        self.__writer.write_line("3 - работать без файла")

        while True:
            choice = self.__reader.read("Ваш выбор: ")
            if choice == "3":
                return TicketStorage()
            if choice in {"1", "2"}:
                path = self.__reader.read("Имя файла: ").strip()
                if not path:
                    self.__writer.write_line("Имя файла не может быть пустым.")
                    continue
                return JsonTicketStorage(
                    path, self.__factory, create_new=(choice == "1")
                )
            self.__writer.write_line("Неверный выбор.")

# Ticket builders

class BaseTicketBuilder(ITicketBuilder, ABC):
    """Shared logic for interactive ticket builders."""

    def __init__(self, writer: IWriter) -> None:
        """Store the writer used for error messages.

        :param writer: Output sink for error messages.
        :return: None.
        """
        self._writer = writer

    def _read_float(self, reader: IFloatReader, prompt: str, validator: IValidator) -> float:
        """Read a float and validate it, retrying on failure.

        :param reader: Reader to pull the value from.
        :param prompt: Prompt passed to the reader.
        :param validator: Validator to apply.
        :return: A validated float.
        :note: On ValueError the error is printed and the user is asked again.
        """
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_int(self, reader: IIntReader, prompt: str, validator: IValidator) -> int:
        """Read an int and validate it, retrying on failure.

        :param reader: Reader to pull the value from.
        :param prompt: Prompt passed to the reader.
        :param validator: Validator to apply.
        :return: A validated int.
        :note: On ValueError the error is printed and the user is asked again.
        """
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

    def _read_str(self, reader: IStringReader, prompt: str, validator: IValidator) -> str:
        """Read a string and validate it, retrying on failure.

        :param reader: Reader to pull the value from.
        :param prompt: Prompt passed to the reader.
        :param validator: Validator to apply.
        :return: A validated string.
        :note: On ValueError the error is printed and the user is asked again.
        """
        while True:
            try:
                value = reader.read(prompt)
                validator.validate(value)
                return value
            except ValueError as error:
                self._writer.write_line(f"Ошибка: {error}")

class RidesTicketBuilder(BaseTicketBuilder):
    """Interactively builds RidesTicket using Abstract Factory."""

    def __init__(
        self,
        float_reader: IFloatReader,
        int_reader: IIntReader,
        writer: IWriter,
        cost_validator: IValidator,
        rides_validator: IValidator,
        ticket_factory: ITicketFactory,
    ) -> None:
        """Store the dependencies.

        :param float_reader: Reader used for the cost.
        :param int_reader: Reader used for the ride count.
        :param writer: Sink for error messages.
        :param cost_validator: Validator for the cost.
        :param rides_validator: Validator for the ride count.
        :return: None.
        """
        super().__init__(writer)
        self.__float_reader = float_reader
        self.__int_reader = int_reader
        self.__cost_validator = cost_validator
        self.__rides_validator = rides_validator
        self.__ticket_factory = ticket_factory

    def build(self) -> ITicket:
        """Interactively build a rides ticket.

        :return: A new RidesTicket.
        :raises ValueError: If validators keep rejecting user input (not expected
            because the helper methods retry).
        """
        cost = self._read_float(
            self.__float_reader, "Введите стоимость билета: ", self.__cost_validator
        )
        rides = self._read_int(
            self.__int_reader, "Введите количество поездок: ", self.__rides_validator
        )
        return self.__ticket_factory.create_rides_ticket(cost, rides)

class UnlimitedTicketBuilder(BaseTicketBuilder):
    """Interactively builds UnlimitedTicket using Abstract Factory."""

    def __init__(
        self,
        float_reader: IFloatReader,
        string_reader: IStringReader,
        writer: IWriter,
        cost_validator: IValidator,
        duration_validator: IValidator,
        ticket_factory: ITicketFactory,
    ) -> None:
        """Store the dependencies.

        :param float_reader: Reader used for the cost.
        :param string_reader: Reader used for the duration.
        :param writer: Sink for error messages.
        :param cost_validator: Validator for the cost.
        :param duration_validator: Validator for the duration.
        :return: None.
        """
        super().__init__(writer)
        self.__float_reader = float_reader
        self.__string_reader = string_reader
        self.__cost_validator = cost_validator
        self.__duration_validator = duration_validator
        self.__ticket_factory = ticket_factory

    def build(self) -> ITicket:
        """Interactively build an unlimited ticket.

        :return: A new UnlimitedTicket.
        :raises ValueError: If validators keep rejecting user input (not expected
            because the helper methods retry).
        """
        cost = self._read_float(
            self.__float_reader, "Введите стоимость билета: ", self.__cost_validator
        )
        duration = self._read_str(
            self.__string_reader,
            "Введите срок действия билета: ",
            self.__duration_validator,
        )
        return self.__ticket_factory.create_unlimited_ticket(cost, duration)

# Commands

class ITicketAdder(ABC):
    """Interface for adding a ticket via a builder."""

    @abstractmethod
    def add(self, builder: ITicketBuilder) -> None:
        """Build a ticket and add it to the receiver.

        :param builder: Builder used to construct the ticket.
        :return: None.
        """
        ...

class TicketAdder(ITicketAdder):
    """Builds a ticket and stores it, reporting errors."""

    def __init__(self, receiver: ITicketReceiver, writer: IWriter) -> None:
        """Store the dependencies.

        :param receiver: Ticket sink.
        :param writer: Sink for success and error messages.
        :return: None.
        """
        self.__receiver = receiver
        self.__writer = writer

    def add(self, builder: ITicketBuilder) -> None:
        """Build and store a ticket.

        :param builder: Builder to obtain the ticket from.
        :return: None.
        :note: ValueError and TypeError raised by the builder are caught and
            reported through the writer.
        """
        try:
            ticket = builder.build()
            self.__receiver.add_ticket(ticket)
            self.__writer.write_line("Билет добавлен.")
        except (ValueError, TypeError) as error:
            self.__writer.write_line(f"Ошибка: {error}")

class ITicketShower(ABC):
    """Interface for showing filtered tickets."""

    @abstractmethod
    def show(self) -> None:
        """Display the tickets.

        :return: None.
        """
        ...

class TicketShower(ITicketShower):
    """Filters and prints tickets using a visitor."""

    def __init__(
        self,
        provider: ITicketProvider,
        ticket_filter: ITicketFilter,
        visitor: ITicketVisitor,
        writer: IWriter,
    ) -> None:
        """Store the dependencies.

        :param provider: Source of tickets.
        :param ticket_filter: Filter applied to the tickets.
        :param visitor: Visitor used to format each ticket.
        :param writer: Sink for output.
        :return: None.
        """
        self.__provider = provider
        self.__filter = ticket_filter
        self.__visitor = visitor
        self.__writer = writer

    def show(self) -> None:
        """Print the filtered tickets.

        :return: None.
        :note: If nothing matches, a placeholder message is printed instead.
        """
        self.__writer.write_line("")
        self.__writer.write_line("Билеты стоимостью меньше 300 руб.:")
        tickets = self.__filter.select(self.__provider.get_tickets())
        if not tickets:
            self.__writer.write_line("Нет подходящих билетов.")
            return
        for ticket in tickets:
            text = ticket.accept(self.__visitor)
            color = getattr(ticket, 'color', None)
            color_name = color.name if color else ""
            self.__writer.write_line(text, color_name)

class ICommand(ABC):
    """Command pattern interface.

    Pattern: Command. Encapsulates a menu action as an object.
    """

    @abstractmethod
    def execute(self) -> bool:
        """Execute the command.

        :return: False if the menu should stop, True otherwise.
        """
        ...

class AddTicketCommand(ICommand):
    """Command that builds and adds a ticket."""

    def __init__(self, adder: ITicketAdder, builder: ITicketBuilder) -> None:
        self.__adder = adder
        self.__builder = builder

    def execute(self) -> bool:
        self.__adder.add(self.__builder)
        return True

class ShowTicketsCommand(ICommand):
    """Command that shows filtered tickets."""

    def __init__(self, shower: ITicketShower) -> None:
        self.__shower = shower

    def execute(self) -> bool:
        self.__shower.show()
        return True

class CloseStorageCommand(ICommand):
    """Command that explicitly closes the JSON file, if it is used."""

    def __init__(self, storage: object, writer: IWriter) -> None:
        self.__storage = storage
        self.__writer = writer

    def execute(self) -> bool:
        close = getattr(self.__storage, "close", None)
        if callable(close):
            close()
            self.__writer.write_line("Файл БД закрыт.")
        else:
            self.__writer.write_line("Файл БД не используется.")
        return True

class ExitCommand(ICommand):
    """Command that stops the menu."""

    def __init__(self, writer: IWriter) -> None:
        self.__writer = writer

    def execute(self) -> bool:
        self.__writer.write_line("Ввод завершён.")
        return False

class CloneTicketCommand(ICommand):
    """Command + Prototype: clone a ticket and optionally edit its fields.

    Pattern: Prototype. ITicket.clone() creates a copy; empty input keeps the
    old field value.
    """

    def __init__(
        self,
        provider: ITicketProvider,
        receiver: ITicketReceiver,
        factory: ITicketFactory,
        reader: IStringReader,
        writer: IWriter,
    ) -> None:
        self.__provider = provider
        self.__receiver = receiver
        self.__factory = factory
        self.__reader = reader
        self.__writer = writer

    def _optional(self, prompt: str, old_value: str) -> Optional[str]:
        value = self.__reader.read(
            f"{prompt} [{old_value}] (Enter — оставить): "
        ).strip()
        return None if value == "" else value

    def execute(self) -> bool:
        tickets = self.__provider.get_tickets()
        if not tickets:
            self.__writer.write_line("Нет билетов для клонирования.")
            return True

        formatter = TextTicketFormatter()
        self.__writer.write_line("Выберите билет:")
        for index, ticket in enumerate(tickets, 1):
            color = getattr(ticket, 'color', None)
            color_name = color.name if color else ""
            self.__writer.write_line(f"{index}. {ticket.accept(formatter)}", color_name)

        raw_index = self.__reader.read("Номер билета: ").strip()
        try:
            selected = tickets[int(raw_index) - 1]
        except (ValueError, IndexError):
            self.__writer.write_line("Неверный номер билета.")
            return True

        # Проверка защиты Proxy должна быть до проверки типов
        if isinstance(selected, ProtectedTicketProxy):
            self.__writer.write_line("Ошибка: Невозможно клонировать/изменить защищенный [PROTECTED] объект.")
            return True

        cost_raw = self._optional("Стоимость", f"{selected.get_cost():.2f}")
        rides_raw = None
        duration_raw = None

        # Сужение типа сработает корректно, так как selected больше не переопределяется
        if isinstance(selected, RidesTicket):
            rides_raw = self._optional("Количество поездок", str(selected.rides))
        elif isinstance(selected, UnlimitedTicket):
            duration_raw = self._optional("Срок действия", selected.duration)
        else:
            self.__writer.write_line("Неизвестный тип билета.")
            return True

        try:
            if cost_raw is None and rides_raw is None and duration_raw is None:
                new_ticket = selected.clone()
            else:
                cost = selected.get_cost() if cost_raw is None else float(cost_raw)
                if isinstance(selected, RidesTicket):
                    rides = selected.rides if rides_raw is None else int(rides_raw)
                    new_ticket = self.__factory.create_rides_ticket(cost, rides)
                else:
                    duration = selected.duration if duration_raw is None else duration_raw
                    new_ticket = self.__factory.create_unlimited_ticket(cost, duration)

                # Сохраняем цвет фона при клонировании
                if hasattr(new_ticket, 'color') and hasattr(selected, 'color'):
                    new_ticket.color = selected.color

        except ValueError as error:
            self.__writer.write_line(f"Ошибка: {error}")
            return True

        self.__receiver.add_ticket(new_ticket)
        self.__writer.write_line("Клон билета добавлен.")
        return True

# Menu

class MenuItem:
    """One menu item: key, title and command."""

    def __init__(self, key: str, title: str, command: ICommand) -> None:
        self.key = key
        self.title = title
        self.command = command

class Menu:
    """Menu made of any number of items."""

    def __init__(self, items: List[MenuItem], writer: IWriter) -> None:
        self.__items = list(items)
        self.__writer = writer

    def run(self, choice_reader: IStringReader) -> None:
        while True:
            self.__writer.write_line("")
            self.__writer.write_line("Меню:")
            for item in self.__items:
                self.__writer.write_line(f"{item.key} - {item.title}")

            choice = choice_reader.read("Ваш выбор: ")
            selected = next((item for item in self.__items if item.key == choice), None)

            if selected is None:
                self.__writer.write_line("Неверный пункт меню.")
                continue

            if not selected.command.execute():
                return

class MenuBuilder:
    """Builder for Menu.

    Pattern: Builder. Allows constructing a menu from any number of items.
    """

    def __init__(self, writer: IWriter) -> None:
        self.__writer = writer
        self.__items: List[MenuItem] = []

    def add_item(self, key: str, title: str, command: ICommand) -> "MenuBuilder":
        self.__items.append(MenuItem(key, title, command))
        return self

    def build(self) -> Menu:
        return Menu(self.__items, self.__writer)

# Compositional root

class TicketSystemFacade:
    """Facade that encapsulates all system business logic except I/O (Facade Pattern)."""

    def __init__(self, storage: Any, factory: ITicketFactory, writer: IWriter):
        self._storage = storage
        self._factory = factory
        self._writer = writer
        self._active_color: Optional[Color] = None

    def set_active_color(self, color_name: str) -> None:
        color = ColorFactory.get_color(color_name)
        if color:
            self._active_color = color
            self._writer.write_line(f"Цвет фона изменен на {color_name}.", color_name)
        else:
            self._writer.write_line(f"Ошибка: Цвет {color_name} не поддерживается.")

    def add_rides_ticket(self, cost: float, rides: int) -> None:
        t = self._factory.create_rides_ticket(cost, rides)
        setattr(t, 'color', self._active_color)  # Использование setattr для безопасного назначения
        self._storage.add_ticket(t)

    def add_unlimited_ticket(self, cost: float, duration: str) -> None:
        t = self._factory.create_unlimited_ticket(cost, duration)
        setattr(t, 'color', self._active_color)  # Использование setattr для безопасного назначения
        self._storage.add_ticket(t)

    def create_group(self, name: str) -> None:
        group = TicketGroup(name, self._active_color)
        self._storage.add_ticket(group)

    def add_to_group(self, group_idx: int, item_idx: int) -> None:
        items = self._storage.get_tickets()
        if 0 <= group_idx < len(items) and 0 <= item_idx < len(items):
            group = items[group_idx]
            item = items[item_idx]
            if isinstance(group, TicketGroup) and group != item:
                if isinstance(item, ProtectedTicketProxy):
                    raise PermissionError("Не удается переместить защищенный [PROTECTED] объект.")
                if item in items:
                    items.remove(item)
                group.add(item)

    def protect_entity(self, index: int) -> None:
        items = self._storage.get_tickets()
        if 0 <= index < len(items) and not isinstance(items[index], ProtectedTicketProxy):
            protected = ProtectedTicketProxy(items[index])
            if hasattr(self._storage, "remove_ticket"):
                # Временно обойти защиту для замены оригинального
                original = items[index]
                self._storage.remove_ticket(index)
                self._storage.add_ticket(protected)

    def remove_entity(self, index: int) -> None:
        if hasattr(self._storage, "remove_ticket"):
            self._storage.remove_ticket(index)

    def get_all(self) -> List[ITicket]:
        return self._storage.get_tickets()

class Task:
    """Compositional root using Abstract Factory, Builder, Command, Prototype, and Structural patterns."""

    def __init__(self) -> None:
        # 1. Bridge + Adapter паттерн (CLI парсинг)
        is_colored = "--colored" in sys.argv
        implementor: IOutputImplementor = ColorConsoleOutput() if is_colored else BWConsoleOutput()
        writer: IWriter = WriterAdapter(implementor)

        string_reader: IStringReader = ConsoleStringReader()
        int_reader: IIntReader = ConsoleIntReader()
        float_reader: IFloatReader = ConsoleFloatReader()

        cost_validator: IValidator = PositiveFloatValidator()
        rides_validator: IValidator = PositiveIntValidator()
        duration_validator: IValidator = DurationValidator()

        ticket_factory: ITicketFactory = ValidatedTicketFactory(
            cost_validator, rides_validator, duration_validator
        )

        storage: Any = StorageLauncher(string_reader, writer, ticket_factory).choose()

        # 2. Decorator паттерн (логирование)
        if "--log" in sys.argv:
            idx = sys.argv.index("--log") + 1
            if idx < len(sys.argv):
                storage = LoggingStorageDecorator(storage, sys.argv[idx], is_json=False)

        if "--log-json" in sys.argv:
            idx = sys.argv.index("--log-json") + 1
            if idx < len(sys.argv):
                storage = LoggingStorageDecorator(storage, sys.argv[idx], is_json=True)

        # 3. Facade паттерн
        facade = TicketSystemFacade(storage, ticket_factory, writer)

        ticket_filter: ITicketFilter = CostFilter(300)
        visitor: ITicketVisitor = TextTicketFormatter()

        rides_builder: ITicketBuilder = RidesTicketBuilder(
            float_reader, int_reader, writer, cost_validator, rides_validator, ticket_factory
        )
        unlimited_builder: ITicketBuilder = UnlimitedTicketBuilder(
            float_reader, string_reader, writer, cost_validator, duration_validator, ticket_factory
        )

        adder: ITicketAdder = TicketAdder(storage, writer)
        shower: ITicketShower = TicketShower(storage, ticket_filter, visitor, writer)

        # Новые команды для структурных паттернов
        class CreateGroupCommand(ICommand):
            def __init__(self, facade: TicketSystemFacade, reader: IStringReader, writer: IWriter):
                self.facade, self.reader, self.writer = facade, reader, writer
            def execute(self) -> bool:
                name = self.reader.read("Group name: ")
                if name:
                    self.facade.create_group(name)
                    self.writer.write_line("Group created.")
                return True

        class AddToGroupCommand(ICommand):
            def __init__(self, facade: TicketSystemFacade, reader: IStringReader, writer: IWriter):
                self.facade, self.reader, self.writer = facade, reader, writer
            def execute(self) -> bool:
                items = self.facade.get_all()
                for i, t in enumerate(items, 1):
                    self.writer.write_line(f"{i}. {t.accept(TextTicketFormatter())}")
                try:
                    g_idx = int(self.reader.read("Group number: ")) - 1
                    t_idx = int(self.reader.read("Ticket number to add: ")) - 1
                    self.facade.add_to_group(g_idx, t_idx)
                    self.writer.write_line("Added to group.")
                except Exception as e:
                    self.writer.write_line(f"Error: {e}")
                return True

        class SetColorCommand(ICommand):
            def __init__(self, facade: TicketSystemFacade, reader: IStringReader):
                self.facade, self.reader = facade, reader
            def execute(self) -> bool:
                color = self.reader.read("Color (red, green, blue, yellow, magenta, cyan, white): ")
                self.facade.set_active_color(color)
                return True

        class ProtectCommand(ICommand):
            def __init__(self, facade: TicketSystemFacade, reader: IStringReader, writer: IWriter):
                self.facade, self.reader, self.writer = facade, reader, writer
            def execute(self) -> bool:
                try:
                    idx = int(self.reader.read("Entity number to protect: ")) - 1
                    self.facade.protect_entity(idx)
                    self.writer.write_line("Entity protected.")
                except Exception as e:
                    self.writer.write_line(f"Error: {e}")
                return True

        class RemoveEntityCommand(ICommand):
            def __init__(self, facade: TicketSystemFacade, reader: IStringReader, writer: IWriter):
                self.facade, self.reader, self.writer = facade, reader, writer
            def execute(self) -> bool:
                try:
                    idx = int(self.reader.read("Entity number to delete: ")) - 1
                    self.facade.remove_entity(idx)
                    self.writer.write_line("Entity deleted.")
                except Exception as e:
                    self.writer.write_line(f"Error: {e}")
                return True

        menu_builder = MenuBuilder(writer)
        menu_builder.add_item(
            "1",
            "добавить билет на фиксированное количество поездок",
            AddTicketCommand(adder, rides_builder),
        )
        menu_builder.add_item(
            "2",
            "добавить безлимитный билет",
            AddTicketCommand(adder, unlimited_builder),
        )
        menu_builder.add_item(
            "3",
            "показать билеты дешевле 300 руб.",
            ShowTicketsCommand(shower),
        )
        menu_builder.add_item(
            "4",
            "клонировать билет",
            CloneTicketCommand(
                storage, storage, ticket_factory, string_reader, writer
            ),
        )
        menu_builder.add_item(
            "5",
            "закрыть файл БД",
            CloseStorageCommand(storage, writer),
        )

        menu_builder.add_item("6", "создать новую группу (папку)", CreateGroupCommand(facade, string_reader, writer))
        menu_builder.add_item("7", "добавить билет в группу", AddToGroupCommand(facade, string_reader, writer))
        menu_builder.add_item("8", "установить цвет фона для новых объектов", SetColorCommand(facade, string_reader))
        menu_builder.add_item("9", "защитить сущность (Proxy)", ProtectCommand(facade, string_reader, writer))
        menu_builder.add_item("10", "удалить сущность", RemoveEntityCommand(facade, string_reader, writer))

        menu_builder.add_item( "-1", "завершить", ExitCommand(writer))

        self.__menu = menu_builder.build()
        self.__choice_reader = string_reader

    def run(self) -> None:
        """Run the menu.

        :return: None.
        """
        self.__menu.run(self.__choice_reader)

if __name__ == "__main__":
    Task().run()
