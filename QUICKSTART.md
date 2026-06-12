# QUICK START GUIDE

Get up and running with the Data Redundancy Removal System in 5 minutes.

## Prerequisites

- Python 3.8+
- MongoDB (or other supported database)
- pip

## Installation (5 minutes)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure Database

Edit `.env` file:

```
DB_TYPE=mongodb
DB_HOST=localhost
DB_PORT=27017
DB_NAME=redundancy_db
```

Or use defaults for local MongoDB.

### Step 3: Start the System

```bash
# Standalone mode
python main.py

# API Server mode
python src/api.py
```

## Quick Examples

### Example 1: Basic Usage (Standalone)

```python
from src.database.service import DataRedundancyService
from config.config import DEFAULT_CONFIG

# Initialize service
service = DataRedundancyService(DEFAULT_CONFIG)
service.connect_database()

# Process data
entries = [
    {"name": "John Doe", "email": "john@example.com"},
    {"name": "John Doe", "email": "john@example.com"},  # Duplicate
    {"name": "Jane Smith", "email": "jane@example.com"}
]

results = service.ingest_data(entries)
print(f"Inserted: {results['inserted']}, Rejected: {results['rejected']}")

service.disconnect_database()
```

### Example 2: Using the REST API

```bash
# Start the API server
python src/api.py

# In another terminal, ingest data
curl -X POST http://localhost:5000/api/v1/data/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "name": "John Doe",
      "email": "john@example.com"
    }
  }'

# Get statistics
curl http://localhost:5000/api/v1/admin/statistics

# Health check
curl http://localhost:5000/api/v1/admin/health
```

### Example 3: Batch Processing

```python
from src.database.service import DataRedundancyService
from config.config import DEFAULT_CONFIG

service = DataRedundancyService(DEFAULT_CONFIG)
service.connect_database()

# Large batch
entries = [
    {"id": i, "name": f"Person {i}", "email": f"p{i}@example.com"}
    for i in range(100)
]

results = service.ingest_data(entries)
print(f"Total: {results['total_entries']}")
print(f"Duplicates: {results['duplicates']}")

service.disconnect_database()
```

### Example 4: Fuzzy Matching

```python
from config.config import SystemConfig, DatabaseConfig, DatabaseType, RedundancyConfig, RedundancyStrategy

config = SystemConfig(
    db_config=DatabaseConfig(
        db_type=DatabaseType.MONGODB,
        host="localhost",
        port=27017
    ),
    redundancy_config=RedundancyConfig(
        strategy=RedundancyStrategy.FUZZY_MATCH,
        similarity_threshold=0.80  # Catches variations
    )
)

service = DataRedundancyService(config)
service.connect_database()

# Will catch: "John Doe", "john doe", "JOHN DOE", etc.
entries = service.ingest_data([...])

service.disconnect_database()
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test class
pytest tests/test_redundancy.py::TestExactMatch -v

# With coverage
pytest tests/ --cov=src
```

## Key Strategies

| Strategy    | When to Use            | Example          |
| ----------- | ---------------------- | ---------------- |
| EXACT_MATCH | Need 100% accuracy     | Database IDs     |
| FUZZY_MATCH | Allow small variations | Names with typos |
| HASH_BASED  | Large datasets         | Bulk data import |
| COMPOSITE   | General purpose        | Most use cases   |

## Configuration Quick Reference

```python
# Minimum config
config = SystemConfig(
    db_config=DatabaseConfig(
        db_type=DatabaseType.MONGODB,
        host="localhost"
    ),
    redundancy_config=RedundancyConfig(
        strategy=RedundancyStrategy.COMPOSITE
    )
)

# Custom thresholds
RedundancyConfig(
    similarity_threshold=0.85,        # Higher = stricter
    false_positive_threshold=0.95,    # Higher = more duplicates marked as FP
    enable_false_positive_detection=True
)

# Compare specific fields only
engine.analyze_redundancy(
    new_entry,
    existing_entries,
    fields_to_check=["name", "email"]  # Only these
)
```

## Troubleshooting

### Connection Failed

```python
# Check database config
from config.config import load_config_from_env
config = load_config_from_env()
print(config.db_config)

# Verify MongoDB is running
# macOS: brew services start mongodb-community
# Or: docker run -p 27017:27017 mongo
```

### Too Many False Positives

```python
# Increase similarity threshold
RedundancyConfig(similarity_threshold=0.95)  # More strict

# Or use exact match
RedundancyConfig(strategy=RedundancyStrategy.EXACT_MATCH)
```

### Slow Processing

```python
# Use hash-based for speed
RedundancyConfig(strategy=RedundancyStrategy.HASH_BASED)

# Increase batch size
SystemConfig(batch_size=500)

# Enable caching
SystemConfig(enable_caching=True)
```

## File Structure Reference

```
task 1/
├── main.py                  ← Entry point
├── src/
│   ├── api.py              ← REST API
│   ├── core/
│   │   ├── models.py       ← Data structures
│   │   └── deduplication_engine.py  ← Core logic
│   └── database/
│       ├── connector.py    ← Database connections
│       └── service.py      ← High-level service
├── config/
│   └── config.py           ← Configuration
├── tests/
│   └── test_redundancy.py  ← Unit tests
├── README.md               ← Full documentation
├── ARCHITECTURE.md         ← System design
├── examples.py             ← Usage examples
└── requirements.txt        ← Dependencies
```

## Next Steps

1. **Try local example**: `python main.py`
2. **Run tests**: `pytest tests/`
3. **Start API**: `python src/api.py`
4. **Read full docs**: See [README.md](README.md)
5. **Explore examples**: See [examples.py](examples.py)
6. **Understand architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)

## Performance Tips

1. **For small datasets** (< 10K records)
   - Use COMPOSITE strategy
   - No optimization needed

2. **For medium datasets** (10K - 1M records)
   - Use HASH_BASED strategy
   - Enable caching
   - Batch size: 100-500

3. **For large datasets** (> 1M records)
   - Use HASH_BASED strategy
   - Batch size: 1000+
   - Implement parallel processing
   - Use database indexes

## API Endpoints Cheat Sheet

```bash
# Ingest single
POST /api/v1/data/ingest

# Ingest batch
POST /api/v1/data/ingest-batch

# Remove duplicate
DELETE /api/v1/data/remove-duplicate/id1/id2

# Get statistics
GET /api/v1/admin/statistics

# Get audit logs
GET /api/v1/admin/audit-logs

# Health check
GET /api/v1/admin/health
```

## Common Issues & Solutions

| Issue                    | Solution                              |
| ------------------------ | ------------------------------------- |
| `ModuleNotFoundError`    | Run `pip install -r requirements.txt` |
| `ConnectionRefusedError` | Start MongoDB or check config         |
| `Too many duplicates`    | Increase `similarity_threshold`       |
| `Too few duplicates`     | Decrease `similarity_threshold`       |
| `Slow processing`        | Use HASH_BASED strategy               |

---

**Ready to go?** Start with `python main.py` and check [README.md](README.md) for detailed documentation.
