"""Unit tests for tickets.py.

Every class is tested in isolation using mock objects for its dependencies.
Data-only classes get lightweight tests that verify their observable behaviour.
Trivial storage wrappers are tested only when they enforce a contract.
"""

import io
import unittest
from contextlib import redirect_stdout
from typing import List, Optional, cast
from unittest.mock import patch

from tickets import (
    ConsoleFloatReader,
    ConsoleIntReader,
    ConsoleStringReader,
    ConsoleWriter,
    CostFilter,
    DurationValidator,
    IIntReader,
    IFloatReader,
    IStringReader,
    ITicket,
    ITicketAdder,
    ITicketBuilder,
    ITicketFilter,
    ITicketProvider,
    ITicketReceiver,
    ITicketShower,
    IWriter,
    IMenuPrinter,
    MenuPrinter,
    PositiveFloatValidator,
    PositiveIntValidator,
    RidesTicket,
    RidesTicketBuilder,
    ShortTicketFormatter,
    TextTicketFormatter,
    TicketAdder,
    TicketMenu,
    TicketShower,
    TicketStorage,
    UnlimitedTicket,
    UnlimitedTicketBuilder,
)

# Mocks

class MockWriter(IWriter):
    """Captures written lines."""

    def __init__(self) -> None:
        self.messages: List[str] = []

    def write_line(self, message: str) -> None:
        self.messages.append(message)

class MockStringReader(IStringReader):
    """Returns queued strings."""

    def __init__(self, values: List[str]) -> None:
        self._values = list(values)

    def read(self, prompt: str) -> str:
        return self._values.pop(0)

class MockIntReader(IIntReader):
    """Returns queued ints."""

    def __init__(self, values: List[int]) -> None:
        self._values = list(values)

    def read(self, prompt: str) -> int:
        return self._values.pop(0)

class MockFloatReader(IFloatReader):
    """Returns queued floats."""

    def __init__(self, values: List[float]) -> None:
        self._values = list(values)

    def read(self, prompt: str) -> float:
        return self._values.pop(0)

class MockReceiver(ITicketReceiver):
    """Captures added tickets."""

    def __init__(self) -> None:
        self.tickets: List[ITicket] = []

    def add_ticket(self, ticket: ITicket) -> None:
        self.tickets.append(ticket)

class MockProvider(ITicketProvider):
    """Returns preset tickets."""

    def __init__(self, tickets: List[ITicket]) -> None:
        self._tickets = tickets

    def get_tickets(self) -> List[ITicket]:
        return list(self._tickets)

class MockBuilder(ITicketBuilder):
    """Returns a preset ticket or raises."""

    def __init__(
        self,
        ticket: Optional[ITicket] = None,
        error: Optional[Exception] = None,
    ) -> None:
        self.ticket = ticket
        self.error = error
        self.calls = 0

    def build(self) -> ITicket:
        self.calls += 1
        if self.error is not None:
            raise self.error
        if self.ticket is None:
            raise ValueError("MockBuilder has no ticket configured.")
        return self.ticket

class MockAdder(ITicketAdder):
    """Captures builder calls."""

    def __init__(self) -> None:
        self.builders: List[ITicketBuilder] = []

    def add(self, builder: ITicketBuilder) -> None:
        self.builders.append(builder)

class MockShower(ITicketShower):
    """Records that it was called."""

    def __init__(self) -> None:
        self.called = 0

    def show(self) -> None:
        self.called += 1

class MockPrinter(IMenuPrinter):
    """Counts calls."""

    def __init__(self) -> None:
        self.calls = 0

    def print_menu(self) -> None:
        self.calls += 1

# Validators

class TestPositiveFloatValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = PositiveFloatValidator()

    def test_accepts_positive_float(self) -> None:
        self.validator.validate(1.5)

    def test_accepts_positive_int_as_float(self) -> None:
        self.validator.validate(3)

    def test_rejects_zero(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(0)

    def test_rejects_negative(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(-1.5)

    def test_rejects_bool(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(True)

    def test_rejects_string(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate("100")

class TestPositiveIntValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = PositiveIntValidator()

    def test_accepts_positive_int(self) -> None:
        self.validator.validate(5)

    def test_rejects_zero(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(0)

    def test_rejects_negative(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(-3)

    def test_rejects_bool(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(True)

    def test_rejects_float(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(1.0)

class TestDurationValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = DurationValidator()

    def test_accepts_allowed_duration(self) -> None:
        self.validator.validate("1 день")

    def test_accepts_case_insensitive(self) -> None:
        self.validator.validate("1 ДЕНЬ")

    def test_accepts_with_whitespace(self) -> None:
        self.validator.validate("  1 год  ")

    def test_rejects_unknown_duration(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate("2 дня")

    def test_rejects_non_string(self) -> None:
        with self.assertRaises(ValueError):
            self.validator.validate(10)

# Tickets

class TestRidesTicket(unittest.TestCase):
    def test_stores_cost_and_rides(self) -> None:
        ticket = RidesTicket(150.0, 10, PositiveFloatValidator(), PositiveIntValidator())
        self.assertEqual(ticket.get_cost(), 150.0)
        self.assertEqual(ticket.cost, 150.0)
        self.assertEqual(ticket.rides, 10)

    def test_rejects_invalid_cost(self) -> None:
        with self.assertRaises(ValueError):
            RidesTicket(-1, 5, PositiveFloatValidator(), PositiveIntValidator())

    def test_rejects_invalid_rides(self) -> None:
        with self.assertRaises(ValueError):
            RidesTicket(100, 0, PositiveFloatValidator(), PositiveIntValidator())

    def test_accept_dispatches_to_visit_rides(self) -> None:
        ticket = RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator())
        visitor = TextTicketFormatter()
        self.assertIn("5 поездок", ticket.accept(visitor))

class TestUnlimitedTicket(unittest.TestCase):
    def test_normalizes_duration(self) -> None:
        ticket = UnlimitedTicket(
            200, "  1 ГОД  ", PositiveFloatValidator(), DurationValidator()
        )
        self.assertEqual(ticket.duration, "1 год")

    def test_rejects_invalid_duration(self) -> None:
        with self.assertRaises(ValueError):
            UnlimitedTicket(200, "2 дня", PositiveFloatValidator(), DurationValidator())

    def test_accept_dispatches_to_visit_unlimited(self) -> None:
        ticket = UnlimitedTicket(
            200, "1 год", PositiveFloatValidator(), DurationValidator()
        )
        visitor = TextTicketFormatter()
        self.assertIn("1 год", ticket.accept(visitor))

# Visitors

class TestTextTicketFormatter(unittest.TestCase):
    def setUp(self) -> None:
        self.formatter = TextTicketFormatter()

    def test_formats_rides(self) -> None:
        ticket = RidesTicket(150.0, 10, PositiveFloatValidator(), PositiveIntValidator())
        result = self.formatter.visit_rides(ticket)
        self.assertIn("10 поездок", result)
        self.assertIn("150.00", result)

    def test_formats_unlimited(self) -> None:
        ticket = UnlimitedTicket(
            200, "1 год", PositiveFloatValidator(), DurationValidator()
        )
        result = self.formatter.visit_unlimited(ticket)
        self.assertIn("1 год", result)
        self.assertIn("200.00", result)

class TestShortTicketFormatter(unittest.TestCase):
    def setUp(self) -> None:
        self.formatter = ShortTicketFormatter()

    def test_formats_rides(self) -> None:
        ticket = RidesTicket(150.0, 10, PositiveFloatValidator(), PositiveIntValidator())
        self.assertEqual(
            self.formatter.visit_rides(ticket), "[10 поездок] 150.00 руб."
        )

    def test_formats_unlimited(self) -> None:
        ticket = UnlimitedTicket(
            200, "1 год", PositiveFloatValidator(), DurationValidator()
        )
        self.assertEqual(self.formatter.visit_unlimited(ticket), "[1 год] 200.00 руб.")

# Storage and Filter

class TestTicketStorage(unittest.TestCase):
    def test_adds_and_returns_tickets(self) -> None:
        storage = TicketStorage()
        ticket = RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator())
        storage.add_ticket(ticket)
        self.assertEqual(len(storage.get_tickets()), 1)

    def test_get_tickets_returns_copy(self) -> None:
        storage = TicketStorage()
        ticket = RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator())
        storage.add_ticket(ticket)
        storage.get_tickets().clear()
        self.assertEqual(len(storage.get_tickets()), 1)

    def test_rejects_non_ticket(self) -> None:
        storage = TicketStorage()
        invalid: ITicket = cast(ITicket, "not a ticket")
        with self.assertRaises(TypeError):
            storage.add_ticket(invalid)

class TestCostFilter(unittest.TestCase):
    def test_filters_strictly_below_limit(self) -> None:
        tickets: List[ITicket] = [
            RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator()),
            RidesTicket(300, 5, PositiveFloatValidator(), PositiveIntValidator()),
            RidesTicket(299.99, 5, PositiveFloatValidator(), PositiveIntValidator()),
        ]
        result = CostFilter(300).select(tickets)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].get_cost(), 100)
        self.assertAlmostEqual(result[1].get_cost(), 299.99)

    def test_returns_empty_list_when_nothing_matches(self) -> None:
        tickets: List[ITicket] = [
            RidesTicket(500, 5, PositiveFloatValidator(), PositiveIntValidator())
        ]
        self.assertEqual(CostFilter(300).select(tickets), [])

# Builders

class TestRidesTicketBuilder(unittest.TestCase):
    def test_build_success(self) -> None:
        builder = RidesTicketBuilder(
            MockFloatReader([150.0]),
            MockIntReader([7]),
            MockWriter(),
            PositiveFloatValidator(),
            PositiveIntValidator(),
        )
        ticket = builder.build()
        self.assertIsInstance(ticket, RidesTicket)
        rides_ticket = cast(RidesTicket, ticket)
        self.assertEqual(rides_ticket.get_cost(), 150.0)
        self.assertEqual(rides_ticket.rides, 7)

    def test_retries_on_invalid_cost(self) -> None:
        writer = MockWriter()
        builder = RidesTicketBuilder(
            MockFloatReader([-1.0, 100.0]),
            MockIntReader([5]),
            writer,
            PositiveFloatValidator(),
            PositiveIntValidator(),
        )
        ticket = builder.build()
        self.assertEqual(ticket.get_cost(), 100.0)
        self.assertTrue(any("Ошибка" in m for m in writer.messages))

    def test_retries_on_invalid_rides(self) -> None:
        writer = MockWriter()
        builder = RidesTicketBuilder(
            MockFloatReader([100.0]),
            MockIntReader([0, 5]),
            writer,
            PositiveFloatValidator(),
            PositiveIntValidator(),
        )
        ticket = builder.build()
        self.assertIsInstance(ticket, RidesTicket)
        rides_ticket = cast(RidesTicket, ticket)
        self.assertEqual(rides_ticket.rides, 5)
        self.assertTrue(any("Ошибка" in m for m in writer.messages))

class TestUnlimitedTicketBuilder(unittest.TestCase):
    def test_build_success(self) -> None:
        builder = UnlimitedTicketBuilder(
            MockFloatReader([200.0]),
            MockStringReader(["1 год"]),
            MockWriter(),
            PositiveFloatValidator(),
            DurationValidator(),
        )
        ticket = builder.build()
        self.assertIsInstance(ticket, UnlimitedTicket)
        unlimited_ticket = cast(UnlimitedTicket, ticket)
        self.assertEqual(unlimited_ticket.duration, "1 год")

    def test_retries_on_invalid_duration(self) -> None:
        writer = MockWriter()
        builder = UnlimitedTicketBuilder(
            MockFloatReader([200.0]),
            MockStringReader(["2 дня", "1 месяц"]),
            writer,
            PositiveFloatValidator(),
            DurationValidator(),
        )
        ticket = builder.build()
        self.assertIsInstance(ticket, UnlimitedTicket)
        unlimited_ticket = cast(UnlimitedTicket, ticket)
        self.assertEqual(unlimited_ticket.duration, "1 месяц")
        self.assertTrue(any("Ошибка" in m for m in writer.messages))

# Menu elements

class TestMenuPrinter(unittest.TestCase):
    def test_prints_menu(self) -> None:
        writer = MockWriter()
        MenuPrinter(writer).print_menu()
        joined = "\n".join(writer.messages)
        self.assertIn("Тип билета:", joined)
        self.assertIn("1 - на фиксированное количество поездок", joined)
        self.assertIn("-1 - завершить ввод", joined)

class TestTicketAdder(unittest.TestCase):
    def test_adds_built_ticket(self) -> None:
        receiver = MockReceiver()
        writer = MockWriter()
        ticket = RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator())
        TicketAdder(receiver, writer).add(MockBuilder(ticket=ticket))
        self.assertEqual(receiver.tickets, [ticket])
        self.assertIn("Билет добавлен.", writer.messages)

    def test_reports_value_error(self) -> None:
        receiver = MockReceiver()
        writer = MockWriter()
        TicketAdder(receiver, writer).add(MockBuilder(error=ValueError("boom")))
        self.assertEqual(receiver.tickets, [])
        self.assertTrue(any("Ошибка" in m and "boom" in m for m in writer.messages))

    def test_reports_type_error(self) -> None:
        receiver = MockReceiver()
        writer = MockWriter()
        TicketAdder(receiver, writer).add(MockBuilder(error=TypeError("bad type")))
        self.assertTrue(any("bad type" in m for m in writer.messages))

class TestTicketShower(unittest.TestCase):
    def test_prints_filtered_tickets(self) -> None:
        tickets: List[ITicket] = [
            RidesTicket(100, 5, PositiveFloatValidator(), PositiveIntValidator()),
            RidesTicket(500, 5, PositiveFloatValidator(), PositiveIntValidator()),
        ]
        writer = MockWriter()
        shower = TicketShower(
            MockProvider(tickets), CostFilter(300), TextTicketFormatter(), writer
        )
        shower.show()
        joined = "\n".join(writer.messages)
        self.assertIn("100.00", joined)
        self.assertNotIn("500.00", joined)

    def test_prints_placeholder_when_empty(self) -> None:
        writer = MockWriter()
        shower = TicketShower(
            MockProvider([]), CostFilter(300), TextTicketFormatter(), writer
        )
        shower.show()
        self.assertTrue(any("Нет подходящих" in m for m in writer.messages))

# Menu

class TestTicketMenu(unittest.TestCase):
    def _menu(
        self,
        choices: List[str],
        adder: Optional[ITicketAdder] = None,
        shower: Optional[ITicketShower] = None,
        writer: Optional[IWriter] = None,
    ) -> TicketMenu:
        return TicketMenu(
            MockStringReader(choices),
            writer or MockWriter(),
            MockPrinter(),
            adder or MockAdder(),
            shower or MockShower(),
            MockBuilder(),
            MockBuilder(),
        )

    def test_exits_on_minus_one(self) -> None:
        adder = MockAdder()
        shower = MockShower()
        menu = self._menu(["-1"], adder=adder, shower=shower)
        menu.run()
        self.assertEqual(adder.builders, [])
        self.assertEqual(shower.called, 1)

    def test_choice_one_uses_rides_builder(self) -> None:
        adder = MockAdder()
        rides = MockBuilder()
        unlimited = MockBuilder()
        menu = TicketMenu(
            MockStringReader(["1", "-1"]),
            MockWriter(),
            MockPrinter(),
            adder,
            MockShower(),
            rides,
            unlimited,
        )
        menu.run()
        self.assertEqual(adder.builders, [rides])

    def test_choice_two_uses_unlimited_builder(self) -> None:
        adder = MockAdder()
        rides = MockBuilder()
        unlimited = MockBuilder()
        menu = TicketMenu(
            MockStringReader(["2", "-1"]),
            MockWriter(),
            MockPrinter(),
            adder,
            MockShower(),
            rides,
            unlimited,
        )
        menu.run()
        self.assertEqual(adder.builders, [unlimited])

    def test_invalid_choice_reports_error(self) -> None:
        writer = MockWriter()
        menu = self._menu(["abc", "-1"], writer=writer)
        menu.run()
        self.assertTrue(any("Неверный тип билета" in m for m in writer.messages))

    def test_printer_called_for_each_iteration(self) -> None:
        printer = MockPrinter()
        menu = TicketMenu(
            MockStringReader(["1", "2", "-1"]),
            MockWriter(),
            printer,
            MockAdder(),
            MockShower(),
            MockBuilder(),
            MockBuilder(),
        )
        menu.run()
        self.assertEqual(printer.calls, 3)

# Console readers / writer

class TestConsoleStringReader(unittest.TestCase):
    @patch("builtins.input", return_value="  hello  ")
    def test_strips_input(self, _mock_input) -> None:
        self.assertEqual(ConsoleStringReader().read("p"), "hello")

class TestConsoleIntReader(unittest.TestCase):
    @patch("builtins.input", side_effect=["abc", "42"])
    def test_retries_until_valid(self, _mock_input) -> None:
        self.assertEqual(ConsoleIntReader().read("p"), 42)

class TestConsoleFloatReader(unittest.TestCase):
    @patch("builtins.input", side_effect=["x", "1.5"])
    def test_retries_until_valid(self, _mock_input) -> None:
        self.assertEqual(ConsoleFloatReader().read("p"), 1.5)

class TestConsoleWriter(unittest.TestCase):
    def test_writes_to_stdout(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            ConsoleWriter().write_line("hi")
        self.assertEqual(buf.getvalue(), "hi\n")

if __name__ == "__main__":
    unittest.main()
