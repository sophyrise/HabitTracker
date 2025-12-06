# Smart Habit Tracker API

A RESTful backend service for tracking daily habits, progress, and statistics.

## Features

- **Manage Habits**: Create, read, update, and delete habits
- **Hierarchical Structure**: Support for sub-habits (habits within habits)
- **Progress Tracking**: Record daily progress for boolean and numeric habits
- **Statistics**: Calculate streaks, completion rates, and averages
- **Flexible Design**: Extensible architecture for future habit types

## Project Structure

```
HabitTracker/
├── habits/
│   ├── core/          # Domain logic (no external dependencies)
│   ├── infra/         # Infrastructure implementations
│   │   ├── in_memory/ # In-memory storage
│   │   ├── sqlite/    # SQLite storage
│   │   └── fastapi/   # FastAPI endpoints
│   └── runner/        # Application entry point
├── tests/             # Comprehensive test suite
├── pyproject.toml     # Project configuration
└── Makefile          # Build automation
```

## Installation

1. Install dependencies:
```bash
make install
```

Or using poetry directly:
```bash
poetry install
```

## Running the Application

```bash
python -m habits.runner.app
```

Or using uvicorn:
```bash
uvicorn habits.runner.app:setup --factory
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Habits

- `POST /habits` - Create a new habit
- `GET /habits` - List all habits
- `GET /habits/{id}` - Get a single habit
- `PUT /habits/{id}` - Update a habit
- `DELETE /habits/{id}` - Delete a habit
- `POST /habits/{id}/subhabits` - Add a sub-habit

### Logs

- `POST /habits/{id}/logs` - Record progress for a habit
- `GET /habits/{id}/logs` - List all logs for a habit

### Statistics

- `GET /habits/{id}/stats` - Get statistics for a habit

## Example Usage

### Create a Habit

```bash
curl -X POST "http://localhost:8000/habits" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Drink Water",
    "description": "Drink 8 glasses of water daily",
    "category": "Health",
    "habit_type": "boolean",
    "target_value": null
  }'
```

### Record Progress

```bash
curl -X POST "http://localhost:8000/habits/{habit_id}/logs" \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2024-01-15",
    "value": 1,
    "completed": true
  }'
```

### Get Statistics

```bash
curl "http://localhost:8000/habits/{habit_id}/stats"
```

## Development

### Format and Lint

```bash
make format
make lint
```

### Run Tests

```bash
make test
```

Or using pytest directly:
```bash
poetry run pytest
```

## Architecture

The project follows clean architecture principles:

- **Core Layer**: Domain models and business logic (no dependencies)
- **Infrastructure Layer**: Implementations (database, API)
- **Runner Layer**: Application setup and configuration

This design ensures:
- Testability: Core logic can be tested without infrastructure
- Flexibility: Easy to swap implementations (in-memory ↔ SQLite)
- Maintainability: Clear separation of concerns

## Design Patterns

- **Repository Pattern**: Abstract data access
- **Protocol/Interface Segregation**: Flexible, testable design
- **Dependency Injection**: Loose coupling via FastAPI dependencies
- **Strategy Pattern**: Extensible statistics calculation

## License

MIT

