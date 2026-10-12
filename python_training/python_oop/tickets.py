# A project to simulate ticket purchase using OOP and best practices

# Option 7

from abc import ABC, abstractmethod
from typing import List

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
    """Narrow ticket interface: cost plus visitor acceptance."""

    @abstractmethod
    def accept(self, visitor: ITicketVisitor) -> str:
        """Let a visitor produce a textual representation of this ticket.

        :param visitor: The visitor to dispatch to.
        :return: The formatted text.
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

# Tickets

class BaseTicket(ITicket, ABC):
    """Common part of a ticket: only cost."""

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

# Storage and Filter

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
    """Interactively builds RidesTicket."""

    def __init__(
        self,
        float_reader: IFloatReader,
        int_reader: IIntReader,
        writer: IWriter,
        cost_validator: IValidator,
        rides_validator: IValidator,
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
        return RidesTicket(cost, rides, self.__cost_validator, self.__rides_validator)

class UnlimitedTicketBuilder(BaseTicketBuilder):
    """Interactively builds UnlimitedTicket."""

    def __init__(
        self,
        float_reader: IFloatReader,
        string_reader: IStringReader,
        writer: IWriter,
        cost_validator: IValidator,
        duration_validator: IValidator,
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
        return UnlimitedTicket(
            cost, duration, self.__cost_validator, self.__duration_validator
        )

# Menu elements

class IMenuPrinter(ABC):
    """Interface for printing the menu."""

    @abstractmethod
    def print_menu(self) -> None:
        """Print the menu.

        :return: None.
        """
        ...

class MenuPrinter(IMenuPrinter):
    """Prints the menu to an IWriter."""

    def __init__(self, writer: IWriter) -> None:
        """Store the writer.

        :param writer: Sink for menu lines.
        :return: None.
        """
        self.__writer = writer

    def print_menu(self) -> None:
        """Print the menu lines through the writer.

        :return: None.
        """
        self.__writer.write_line("")
        self.__writer.write_line("Тип билета:")
        self.__writer.write_line("1 - на фиксированное количество поездок")
        self.__writer.write_line("2 - безлимитный на ограниченный срок")
        self.__writer.write_line("-1 - завершить ввод")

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

# Menu (only orchestration)

class TicketMenu:
    """Orchestrates menu printing, input, adding and showing."""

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
        """Store the dependencies.

        :param choice_reader: Reader used to get the user's menu choice.
        :param writer: Sink for status messages.
        :param printer: Prints the menu.
        :param adder: Adds tickets built by a given builder.
        :param shower: Shows the filtered tickets at the end.
        :param rides_builder: Builder for rides tickets.
        :param unlimited_builder: Builder for unlimited tickets.
        :return: None.
        """
        self.__choice_reader = choice_reader
        self.__writer = writer
        self.__printer = printer
        self.__adder = adder
        self.__shower = shower
        self.__rides_builder = rides_builder
        self.__unlimited_builder = unlimited_builder

    def run(self) -> None:
        """Run the input loop and then show the filtered tickets.

        :return: None.
        """
        self.__input_loop()
        self.__shower.show()

    def __input_loop(self) -> None:
        """Run the input loop until the user enters '-1'.

        :return: None.
        :note: Any unrecognized choice prints an error and asks again.
        """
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

# Compositional root

class Task:
    """Compositional root: builds dependencies and runs the menu."""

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
        """Run the menu.

        :return: None.
        """
        self.__menu.run()

if __name__ == "__main__":
    Task().run()
