from .model import BankAccount


class BankAccountBuilder:
    """Builder class for creating BankAccount instances with validation and fluent interface.

    Implements the Builder design pattern to provide a clean, flexible way to construct
    BankAccount objects with optional validation and default values.
    """

    def __init__(self):
        self._id: int = 0
        self._account_number: str = ""
        self._account_holder_name: str = ""
        self._balance: float = 0.0
        self._validated: bool = False

    def with_id(self, id: int) -> "BankAccountBuilder":
        """Set the account ID.

        Args:
            id: The unique identifier for the account

        Returns:
            Self for method chaining
        """
        self._id = id
        return self

    def with_account_number(self, account_number: str) -> "BankAccountBuilder":
        """Set the account number.

        Args:
            account_number: The account number string

        Returns:
            Self for method chaining
        """
        self._account_number = account_number
        return self

    def with_account_holder_name(self, account_holder_name: str) -> "BankAccountBuilder":
        """Set the account holder name.

        Args:
            account_holder_name: The name of the account holder

        Returns:
            Self for method chaining
        """
        self._account_holder_name = account_holder_name
        return self

    def with_balance(self, balance: float) -> "BankAccountBuilder":
        """Set the initial balance.

        Args:
            balance: The initial account balance

        Returns:
            Self for method chaining
        """
        self._balance = balance
        return self

    def with_validation(self, validate: bool = True) -> "BankAccountBuilder":
        """Enable or disable validation on build.

        Args:
            validate: Whether to perform validation when building

        Returns:
            Self for method chaining
        """
        self._validated = validate
        return self

    def _validate(self) -> None:
        """Validate the account data before building.

        Raises:
            ValueError: If validation fails
        """
        if not self._account_number or not self._account_number.strip():
            raise ValueError("Account number cannot be empty")

        if not self._account_holder_name or not self._account_holder_name.strip():
            raise ValueError("Account holder name cannot be empty")

        if self._balance < 0:
            raise ValueError("Balance cannot be negative")

    def build(self) -> BankAccount:
        """Build and return the BankAccount instance.

        Returns:
            A new BankAccount instance with the specified properties

        Raises:
            ValueError: If validation is enabled and validation fails
        """
        if self._validated:
            self._validate()

        return BankAccount(
            id=self._id,
            account_number=self._account_number,
            account_holder_name=self._account_holder_name,
            balance=self._balance,
        )

    def reset(self) -> "BankAccountBuilder":
        """Reset the builder to initial state.

        Returns:
            Self for method chaining
        """
        self._id = 0
        self._account_number = ""
        self._account_holder_name = ""
        self._balance = 0.0
        self._validated = False
        return self
