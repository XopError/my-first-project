# A project to simulate ticket purchase using OOP and best practices

# Option 7

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import copy
import json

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
    def write_line(self, message: str) -> None:
        """Write a single line of text.

        :param message: Text to write.
        :return: None.
        """
        ...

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

# Readers and Writer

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

class ConsoleWriter(IWriter):
    """Writes messages to the console."""

    def write_line(self, message: str) -> None:
        """Print a single line to stdout.

        :param message: Text to print.
        :return: None.
        """
        print(message)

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
            self.__writer.write_line(ticket.accept(self.__visitor))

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
            self.__writer.write_line(f"{index}. {ticket.accept(formatter)}")

        raw_index = self.__reader.read("Номер билета: ").strip()
        try:
            old = tickets[int(raw_index) - 1]
        except (ValueError, IndexError):
            self.__writer.write_line("Неверный номер билета.")
            return True

        cost_raw = self._optional("Стоимость", f"{old.get_cost():.2f}")
        rides_raw = None
        duration_raw = None

        if isinstance(old, RidesTicket):
            rides_raw = self._optional("Количество поездок", str(old.rides))
        elif isinstance(old, UnlimitedTicket):
            duration_raw = self._optional("Срок действия", old.duration)
        else:
            self.__writer.write_line("Неизвестный тип билета.")
            return True

        try:
            if cost_raw is None and rides_raw is None and duration_raw is None:
                new_ticket = old.clone()
            else:
                cost = old.get_cost() if cost_raw is None else float(cost_raw)
                if isinstance(old, RidesTicket):
                    rides = old.rides if rides_raw is None else int(rides_raw)
                    new_ticket = self.__factory.create_rides_ticket(cost, rides)
                else:
                    duration = old.duration if duration_raw is None else duration_raw
                    new_ticket = self.__factory.create_unlimited_ticket(cost, duration)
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

class Task:
    """Compositional root using Abstract Factory, Builder, Command, Prototype
    and Lazy initialization.
    """

    def __init__(self) -> None:
        """Wire up all components.

        :return: None.
        """
        writer: IWriter = ConsoleWriter()
        string_reader: IStringReader = ConsoleStringReader()
        int_reader: IIntReader = ConsoleIntReader()
        float_reader: IFloatReader = ConsoleFloatReader()

        cost_validator: IValidator = PositiveFloatValidator()
        rides_validator: IValidator = PositiveIntValidator()
        duration_validator: IValidator = DurationValidator()

        ticket_factory: ITicketFactory = ValidatedTicketFactory(
            cost_validator, rides_validator, duration_validator
        )

        storage: TicketStorage = StorageLauncher(
            string_reader, writer, ticket_factory
        ).choose()

        ticket_filter: ITicketFilter = CostFilter(300)
        visitor: ITicketVisitor = TextTicketFormatter()

        rides_builder: ITicketBuilder = RidesTicketBuilder(
            float_reader,
            int_reader,
            writer,
            cost_validator,
            rides_validator,
            ticket_factory,
        )
        unlimited_builder: ITicketBuilder = UnlimitedTicketBuilder(
            float_reader,
            string_reader,
            writer,
            cost_validator,
            duration_validator,
            ticket_factory,
        )

        adder: ITicketAdder = TicketAdder(storage, writer)
        shower: ITicketShower = TicketShower(storage, ticket_filter, visitor, writer)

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
        menu_builder.add_item(
            "-1",
            "завершить",
            ExitCommand(writer),
        )

        self.__menu = menu_builder.build()
        self.__choice_reader = string_reader

    def run(self) -> None:
        """Run the menu.

        :return: None.
        """
        self.__menu.run(self.__choice_reader)

if __name__ == "__main__":
    Task().run()
