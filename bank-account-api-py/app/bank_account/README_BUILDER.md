# BankAccount Builder Pattern

## Overview

The `BankAccountBuilder` class implements the Builder design pattern to provide a clean, flexible, and validated way to construct `BankAccount` objects. This pattern offers several advantages over direct constructor calls:

- **Fluent Interface**: Method chaining for readable, expressive code
- **Optional Validation**: Built-in validation that can be enabled when needed
- **Flexibility**: Set only the properties you need
- **Reusability**: Reset and reuse the same builder instance
- **Maintainability**: Easy to extend with additional properties or validation rules

## Basic Usage

### Simple Account Creation

```python
from app.bank_account.builder import BankAccountBuilder

# Create a basic account
builder = BankAccountBuilder()
account = (
    builder
    .with_id(1)
    .with_account_number("ACC-001")
    .with_account_holder_name("John Doe")
    .with_balance(1000.0)
    .build()
)
```

### Account Creation with Validation

```python
from app.bank_account.builder import BankAccountBuilder

# Enable validation to ensure data integrity
builder = BankAccountBuilder()
try:
    account = (
        builder
        .with_id(1)
        .with_account_number("ACC-001")
        .with_account_holder_name("Jane Smith")
        .with_balance(500.0)
        .with_validation(True)  # Enable validation
        .build()
    )
except ValueError as e:
    print(f"Validation failed: {e}")
```

### Creating Multiple Accounts

```python
from app.bank_account.builder import BankAccountBuilder

builder = BankAccountBuilder()
accounts = []

# Create multiple accounts using reset()
for i in range(5):
    account = (
        builder
        .with_id(i + 1)
        .with_account_number(f"ACC-{i:03d}")
        .with_account_holder_name(f"User {i + 1}")
        .with_balance(1000.0 * (i + 1))
        .build()
    )
    accounts.append(account)
    builder.reset()  # Reset for next account
```

## Validation Rules

When validation is enabled with `.with_validation(True)`, the builder enforces:

1. **Account Number**: Cannot be empty or whitespace-only
2. **Account Holder Name**: Cannot be empty or whitespace-only
3. **Balance**: Cannot be negative

```python
# These will raise ValueError when validation is enabled:

# Empty account number
builder.with_account_holder_name("John").with_validation().build()  
# ValueError: Account number cannot be empty

# Empty account holder name
builder.with_account_number("ACC-001").with_validation().build()
# ValueError: Account holder name cannot be empty

# Negative balance
builder.with_balance(-100).with_validation().build()
# ValueError: Balance cannot be negative
```

## Integration with Existing Code

### Usage in Service Layer

```python
from app.bank_account.builder import BankAccountBuilder
from app.bank_account.service import BankAccountService

def create_new_account(account_number: str, holder_name: str, initial_balance: float):
    """Create a new bank account using the builder pattern."""
    builder = BankAccountBuilder()
    
    try:
        account = (
            builder
            .with_account_number(account_number)
            .with_account_holder_name(holder_name)
            .with_balance(initial_balance)
            .with_validation(True)
            .build()
        )
        BankAccountService.create_account(account)
        return account
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### Usage in Data Initialization

The builder is already integrated into the data initialization process in `app/services/populate_data.py`:

```python
from app.bank_account.builder import BankAccountBuilder

def populate_account_data():
    """Initialize bank accounts with sample data using Builder pattern."""
    builder = BankAccountBuilder()
    accounts = []
    
    for i in range(20):
        account = (
            builder
            .with_id(i + 1)
            .with_account_number(f"Account {i}")
            .with_account_holder_name(names[i % len(names)])
            .with_balance(float(random.randint(10, 10010)))
            .build()
        )
        accounts.append(account)
        builder.reset()
```

## Advanced Features

### Partial Account Creation

You can create accounts with only the properties you need:

```python
builder = BankAccountBuilder()
account = builder.with_account_number("ACC-999").with_balance(250.0).build()

# Results in:
# - account_number: "ACC-999"
# - balance: 250.0
# - id: 0 (default)
# - account_holder_name: "" (default)
```

### Reusing Builder Instances

```python
builder = BankAccountBuilder()

# Create first account
account1 = builder.with_id(1).with_account_number("ACC-001").build()

# Reset and create another
account2 = builder.reset().with_id(2).with_account_number("ACC-002").build()
```

### Conditional Validation

```python
def create_account(data: dict, validate: bool = False):
    builder = BankAccountBuilder()
    account = (
        builder
        .with_account_number(data.get("accountNumber"))
        .with_account_holder_name(data.get("accountHolderName"))
        .with_balance(data.get("balance", 0.0))
        .with_validation(validate)  # Conditionally enable validation
        .build()
    )
    return account
```

## Benefits Over Direct Constructor

### Before (Direct Constructor):
```python
account = BankAccount(1, "ACC-001", "John Doe", 1000.0)
# Issues: 
# - Positional arguments are error-prone
# - No validation
# - Not self-documenting
```

### After (Builder Pattern):
```python
account = (
    BankAccountBuilder()
    .with_id(1)
    .with_account_number("ACC-001")
    .with_account_holder_name("John Doe")
    .with_balance(1000.0)
    .with_validation(True)
    .build()
)
# Benefits:
# - Clear, self-documenting code
# - Optional validation
# - Flexible - set only what you need
# - Easy to extend
```

## Testing

Comprehensive unit tests are available in `tests/unit/test_bank_account_builder.py`, covering:

- Basic account creation
- Method chaining
- Validation rules
- Reset functionality
- Edge cases
- Multiple builder instances

Run tests with:
```bash
pytest tests/unit/test_bank_account_builder.py -v
```
