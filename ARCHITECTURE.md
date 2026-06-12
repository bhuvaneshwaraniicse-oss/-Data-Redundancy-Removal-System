# SYSTEM ARCHITECTURE

## Overview

The Data Redundancy Removal System is designed with a modular, layered architecture that supports multiple redundancy detection strategies and cloud database providers.

```
┌─────────────────────────────────────────────────────────────┐
│                        REST API Layer                        │
│                    (Flask-RESTX Endpoints)                   │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼─────────────────────────────────────────────────┐
│                    Service Layer                             │
│          DataRedundancyService (Business Logic)              │
└────────────┬─────────────────────────────────────────────────┘
             │
    ┌────────┴──────────────┬──────────────────┐
    │                       │                  │
┌───▼──────────────┐  ┌────▼──────────┐  ┌──▼──────────────┐
│ Deduplication    │  │ Data Validator│  │ Database        │
│ Engine           │  │               │  │ Abstraction     │
├──────────────────┤  ├───────────────┤  ├─────────────────┤
│ Exact Match      │  │ Field Check   │  │ MongoDB         │
│ Fuzzy Match      │  │ Quality Score │  │ Firestore       │
│ Hash-Based       │  │ Data Quality  │  │ PostgreSQL      │
│ Semantic         │  │ Validation    │  │ MySQL           │
│ Composite        │  │               │  │                 │
└──────────────────┘  └───────────────┘  └─────────────────┘
```

## Component Description

### 1. REST API Layer (`src/api.py`)

- Flask-RESTX based REST API
- Endpoints for data ingestion (single & batch)
- Duplicate removal operations
- Statistics and audit log retrieval
- Health checks

**Key Endpoints:**

- `POST /api/v1/data/ingest` - Single entry ingestion
- `POST /api/v1/data/ingest-batch` - Batch ingestion
- `DELETE /api/v1/data/remove-duplicate/<id>/<duplicate_of>` - Remove duplicate
- `GET /api/v1/admin/statistics` - Get statistics
- `GET /api/v1/admin/audit-logs` - Get audit logs

### 2. Service Layer (`src/database/service.py`)

- Orchestrates the entire redundancy removal process
- Handles database connections
- Manages data flow between components
- Records audit logs
- Provides high-level operations

**Key Methods:**

- `process_entry()` - Validate and process single entry
- `ingest_data()` - Batch data processing
- `remove_duplicate()` - Remove duplicate entry
- `get_statistics()` - System statistics
- `get_audit_logs()` - Audit trail

### 3. Deduplication Engine (`src/core/deduplication_engine.py`)

- Core logic for redundancy detection
- Multiple strategy implementations
- Configurable similarity thresholds
- False positive detection

**Strategies:**

- **EXACT_MATCH**: Bit-for-bit identical comparison
- **FUZZY_MATCH**: Sequence similarity with configurable threshold
- **HASH_BASED**: SHA-256 hash comparison
- **SEMANTIC**: Vector-based semantic similarity
- **COMPOSITE**: Multi-strategy combination

### 4. Data Validator (`src/core/deduplication_engine.py`)

- Entry validation
- Data quality assessment
- Field presence validation
- Quality scoring

### 5. Database Abstraction Layer (`src/database/connector.py`)

- Abstract base class for all connectors
- Implementations for multiple databases
- Factory pattern for connector creation
- Unified interface for all operations

**Supported Databases:**

- MongoDB
- Google Firestore
- PostgreSQL (extensible)
- MySQL (extensible)

### 6. Data Models (`src/core/models.py`)

- DataEntry: Represents a data record
- ValidationResult: Validation output
- RedundancyAnalysis: Redundancy detection result
- ProcessingResult: Final processing decision
- AuditLog: Audit trail entry

## Data Flow

### Single Entry Processing Flow

```
Entry Input
    ↓
Validation
    ├─ Valid? → Continue
    └─ Invalid? → REJECT
    ↓
Fetch Existing Entries
    ↓
Redundancy Analysis
    ├─ EXACT_DUPLICATE → Flag as duplicate
    ├─ FUZZY_DUPLICATE → Flag as duplicate
    ├─ UNIQUE → Mark as unique
    └─ UNCERTAIN → Apply FP detection
    ↓
False Positive Detection
    ├─ Is False Positive? → Accept entry
    └─ Is Real Duplicate? → Reject entry
    ↓
Decision
    ├─ ACCEPT → Insert into database
    └─ REJECT → Skip entry
    ↓
Audit Log Entry
    ↓
Return Result
```

### Batch Processing Flow

```
Batch Input
    ↓
For Each Entry:
    ├─ Validate
    ├─ Check Redundancy
    ├─ Detect False Positives
    ├─ Make Decision
    └─ Log Result
    ↓
Collect Results
    ├─ Inserted Entries
    ├─ Rejected Entries
    ├─ Duplicates Found
    └─ False Positives
    ↓
Insert Valid Entries
    ↓
Return Summary Statistics
```

## Configuration Management

Configuration is hierarchical:

```
Environment Variables (.env)
    ↓
load_config_from_env()
    ↓
SystemConfig
    ├─ DatabaseConfig
    │  ├─ db_type
    │  ├─ host/port
    │  ├─ credentials
    │  └─ connection options
    │
    ├─ RedundancyConfig
    │  ├─ strategy
    │  ├─ similarity_threshold
    │  ├─ false_positive_detection
    │  └─ semantic model
    │
    └─ System Options
       ├─ batch_size
       ├─ caching
       └─ audit_logging
```

## Strategy Comparison

| Strategy    | Speed  | Accuracy | Memory   | Best For                  |
| ----------- | ------ | -------- | -------- | ------------------------- |
| EXACT_MATCH | ⚡⚡⚡ | 100%     | Low      | Simple, identical records |
| FUZZY_MATCH | ⚡⚡   | 95%      | Medium   | Text variations           |
| HASH_BASED  | ⚡⚡⚡ | 100%     | Very Low | Large datasets            |
| SEMANTIC    | ⚡     | 90%      | High     | Content similarity        |
| COMPOSITE   | ⚡⚡   | 99%      | Medium   | Production (recommended)  |

## Error Handling

```python
Try:
    1. Database Connection
    2. Data Validation
    3. Redundancy Analysis
    4. Database Operation
Except:
    - Connection Error → Log & return error
    - Validation Error → Skip entry, log reason
    - Analysis Error → Fallback to simpler strategy
    - Database Error → Rollback, log error
Finally:
    - Log audit entry
    - Cleanup resources
```

## Security Considerations

1. **Authentication**: Use database credentials from environment variables
2. **Input Validation**: All data validated before processing
3. **Access Control**: Implement via reverse proxy/API gateway
4. **Audit Logging**: All operations logged with timestamps
5. **Data Privacy**: Consider encryption for sensitive fields

## Scalability Patterns

### Horizontal Scaling

- Use API Gateway (nginx, load balancer)
- Multiple API instances
- Shared database backend
- Message queue for async processing

### Vertical Scaling

- Increase batch sizes
- Enable result caching
- Use hash-based strategy
- Database connection pooling

### Database Optimization

- Create indexes on comparison fields
- Partition large collections
- Archive old audit logs
- Use read replicas for analysis

## Testing Strategy

### Unit Tests

- Individual component testing
- Edge case coverage
- Strategy comparison testing

### Integration Tests

- End-to-end data flow
- Database operations
- API endpoint testing

### Performance Tests

- Batch processing speed
- Strategy efficiency
- Memory usage
- Database query performance

## Deployment Considerations

### Local Development

```bash
python main.py              # Run standalone
python -m pytest tests/     # Run tests
python src/api.py           # Start API
```

### Docker Deployment

```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "src/api.py"]
```

### Cloud Deployment

- AWS ECS/Lambda
- Google Cloud Run
- Azure Container Instances
- Kubernetes

## Monitoring & Observability

### Metrics to Monitor

- Entries processed per minute
- Duplicate detection rate
- False positive rate
- API response time
- Database query latency
- Error rate

### Logging

- All operations logged
- Structured logging format
- Log aggregation (ELK, Splunk, etc.)
- Alert thresholds configured

### Health Checks

- Database connectivity
- API responsiveness
- Audit log health
- Resource utilization

## Performance Optimization Tips

1. **For Large Datasets**
   - Use HASH_BASED strategy
   - Increase batch_size
   - Enable caching
   - Use database indexes

2. **For Complex Data**
   - Use COMPOSITE strategy
   - Lower similarity_threshold
   - Increase FP detection threshold
   - Process in smaller batches

3. **For Production**
   - Use connection pooling
   - Enable audit logging
   - Implement rate limiting
   - Use caching layer

## Future Enhancements

1. Machine Learning-based duplicate detection
2. Real-time monitoring dashboard
3. Multi-tenant support
4. GraphQL API
5. Streaming data support
6. Advanced analytics
7. Custom deduplication rules
8. Scheduled background jobs

---

For implementation details, refer to specific module documentation.
