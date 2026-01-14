import pytest

from app.bank_account.builder import BankAccountBuilder
from app.bank_account.model import BankAccount


class TestBankAccountBuilder:
    """Test suite for BankAccountBuilder class."""

    def test_builder_creates_basic_account(self):
        """Test that builder creates a basic account with all properties."""
        builder = BankAccountBuilder()
        account = (
            builder.with_id(1)
            .with_account_number("ACC-001")
            .with_account_holder_name("John Doe")
            .with_balance(1000.0)
            .build()
        )

        assert isinstance(account, BankAccount)
        assert account.id == 1
        assert account.account_number == "ACC-001"
        assert account.account_holder_name == "John Doe"
        assert account.balance == 1000.0

    def test_builder_creates_account_with_zero_balance(self):
        """Test that builder can create account with zero balance."""
        builder = BankAccountBuilder()
        account = (
            builder.with_id(2)
            .with_account_number("ACC-002")
            .with_account_holder_name("Jane Smith")
            .with_balance(0.0)
            .build()
        )

        assert account.balance == 0.0

    def test_builder_creates_account_with_default_values(self):
        """Test that builder creates account with default values when not specified."""
        builder = BankAccountBuilder()
        account = builder.build()

        assert account.id == 0
        assert account.account_number == ""
        assert account.account_holder_name == ""
        assert account.balance == 0.0

    def test_builder_method_chaining(self):
        """Test that all builder methods return self for chaining."""
        builder = BankAccountBuilder()

        result = builder.with_id(1)
        assert result is builder

        result = builder.with_account_number("ACC-001")
        assert result is builder

        result = builder.with_account_holder_name("John Doe")
        assert result is builder

        result = builder.with_balance(500.0)
        assert result is builder

        result = builder.with_validation(True)
        assert result is builder

    def test_builder_can_be_reused_with_reset(self):
        """Test that builder can be reset and reused for multiple accounts."""
        builder = BankAccountBuilder()

        # Create first account
        account1 = (
            builder.with_id(1)
            .with_account_number("ACC-001")
            .with_account_holder_name("Alice")
            .with_balance(1000.0)
            .build()
        )

        # Reset and create second account
        account2 = (
            builder.reset()
            .with_id(2)
            .with_account_number("ACC-002")
            .with_account_holder_name("Bob")
            .with_balance(2000.0)
            .build()
        )

        assert account1.id == 1
        assert account1.account_holder_name == "Alice"
        assert account2.id == 2
        assert account2.account_holder_name == "Bob"

    def test_builder_validation_empty_account_number(self):
        """Test that validation fails when account number is empty."""
        builder = BankAccountBuilder()

        with pytest.raises(ValueError, match="Account number cannot be empty"):
            builder.with_id(1).with_account_holder_name("John").with_validation().build()

    def test_builder_validation_whitespace_account_number(self):
        """Test that validation fails when account number is only whitespace."""
        builder = BankAccountBuilder()

        with pytest.raises(ValueError, match="Account number cannot be empty"):
            (
                builder.with_account_number("   ")
                .with_account_holder_name("John")
                .with_validation()
                .build()
            )

    def test_builder_validation_empty_account_holder_name(self):
        """Test that validation fails when account holder name is empty."""
        builder = BankAccountBuilder()

        with pytest.raises(ValueError, match="Account holder name cannot be empty"):
            builder.with_account_number("ACC-001").with_validation().build()

    def test_builder_validation_whitespace_account_holder_name(self):
        """Test that validation fails when account holder name is only whitespace."""
        builder = BankAccountBuilder()

        with pytest.raises(ValueError, match="Account holder name cannot be empty"):
            (
                builder.with_account_number("ACC-001")
                .with_account_holder_name("   ")
                .with_validation()
                .build()
            )

    def test_builder_validation_negative_balance(self):
        """Test that validation fails when balance is negative."""
        builder = BankAccountBuilder()

        with pytest.raises(ValueError, match="Balance cannot be negative"):
            (
                builder.with_account_number("ACC-001")
                .with_account_holder_name("John")
                .with_balance(-100.0)
                .with_validation()
                .build()
            )

    def test_builder_validation_passes_with_valid_data(self):
        """Test that validation passes with all valid data."""
        builder = BankAccountBuilder()
        account = (
            builder.with_id(1)
            .with_account_number("ACC-001")
            .with_account_holder_name("John Doe")
            .with_balance(500.0)
            .with_validation()
            .build()
        )

        assert account.account_number == "ACC-001"
        assert account.account_holder_name == "John Doe"
        assert account.balance == 500.0

    def test_builder_without_validation_allows_invalid_data(self):
        """Test that builder without validation allows invalid data."""
        builder = BankAccountBuilder()

        # Should not raise exception
        account = builder.with_balance(-100.0).build()
        assert account.balance == -100.0

        # Should not raise exception for empty values
        account2 = BankAccountBuilder().build()
        assert account2.account_number == ""

    def test_builder_validation_can_be_disabled(self):
        """Test that validation can be explicitly disabled."""
        builder = BankAccountBuilder()
        account = builder.with_balance(-500.0).with_validation(False).build()

        assert account.balance == -500.0

    def test_builder_partial_data_entry(self):
        """Test that builder works with partial data entry."""
        builder = BankAccountBuilder()
        account = builder.with_account_number("ACC-999").with_balance(250.0).build()

        assert account.account_number == "ACC-999"
        assert account.balance == 250.0
        assert account.id == 0
        assert account.account_holder_name == ""

    def test_builder_creates_independent_instances(self):
        """Test that each build creates an independent BankAccount instance."""
        builder = BankAccountBuilder()
        account1 = (
            builder.with_id(1)
            .with_account_number("ACC-001")
            .with_account_holder_name("Alice")
            .with_balance(1000.0)
            .build()
        )

        # Build second account without reset (should have same properties)
        account2 = builder.build()

        # Modify account1
        account1.balance = 500.0

        # account2 should not be affected
        assert account2.balance == 1000.0

    def test_builder_with_large_balance(self):
        """Test that builder handles large balance values."""
        builder = BankAccountBuilder()
        account = (
            builder.with_id(100)
            .with_account_number("ACC-100")
            .with_account_holder_name("Wealthy Client")
            .with_balance(1000000.50)
            .build()
        )

        assert account.balance == 1000000.50

    def test_builder_with_decimal_balance(self):
        """Test that builder handles decimal balance values correctly."""
        builder = BankAccountBuilder()
        account = (
            builder.with_account_number("ACC-DEC")
            .with_account_holder_name("Test User")
            .with_balance(123.45)
            .build()
        )

        assert account.balance == 123.45

    def test_builder_reset_clears_all_fields(self):
        """Test that reset clears all builder fields including validation flag."""
        builder = BankAccountBuilder()
        builder.with_id(99).with_account_number("TEST").with_validation(True)

        builder.reset()

        assert builder._id == 0
        assert builder._account_number == ""
        assert builder._account_holder_name == ""
        assert builder._balance == 0.0
        assert builder._validated is False

    def test_builder_reset_returns_self(self):
        """Test that reset returns self for method chaining."""
        builder = BankAccountBuilder()
        result = builder.reset()

        assert result is builder

    def test_multiple_builders_are_independent(self):
        """Test that multiple builder instances are independent."""
        builder1 = BankAccountBuilder()
        builder2 = BankAccountBuilder()

        builder1.with_id(1).with_account_number("ACC-001")
        builder2.with_id(2).with_account_number("ACC-002")

        account1 = builder1.build()
        account2 = builder2.build()

        assert account1.id == 1
        assert account2.id == 2
        assert account1.account_number == "ACC-001"
        assert account2.account_number == "ACC-002"
