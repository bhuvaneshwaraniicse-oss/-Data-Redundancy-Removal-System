"""
Example usage patterns for Data Redundancy Removal System
"""

from src.database.service import DataRedundancyService
from src.core.deduplication_engine import DeduplicationEngine, DataValidator
from config.config import (
    SystemConfig,
    DatabaseConfig,
    DatabaseType,
    RedundancyConfig,
    RedundancyStrategy
)


# Example 1: Basic Setup with MongoDB
def example_basic_mongodb():
    """Example: Basic setup with MongoDB"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.COMPOSITE,
            similarity_threshold=0.85
        )
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # Sample data
    entries = [
        {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-0001"
        },
        {
            "name": "Jane Smith",
            "email": "jane@example.com",
            "phone": "+1-555-0002"
        }
    ]
    
    results = service.ingest_data(entries)
    print(f"Inserted: {results['inserted']}, Rejected: {results['rejected']}")
    
    service.disconnect_database()


# Example 2: Fuzzy Matching with Similarity Threshold
def example_fuzzy_matching():
    """Example: Fuzzy matching to find similar records"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.FUZZY_MATCH,
            similarity_threshold=0.80  # Lower threshold catches more variations
        )
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # This might be detected as fuzzy duplicate
    entry = {
        "name": "john doe",  # Lowercase
        "email": "JOHN@EXAMPLE.COM",  # Uppercase
        "phone": "555-0001"  # Format variation
    }
    
    result = service.process_entry(entry)
    print(f"Classification: {result.redundancy_analysis.classification}")
    print(f"Confidence: {result.redundancy_analysis.confidence:.2f}")
    
    service.disconnect_database()


# Example 3: Hash-Based Detection (Most Efficient)
def example_hash_based():
    """Example: Hash-based detection for large datasets"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.HASH_BASED,
            hash_algorithm="sha256"
        )
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # Hash-based is perfect for exact duplicates in large datasets
    large_dataset = [{"id": i, "data": f"record_{i}"} for i in range(1000)]
    
    results = service.ingest_data(large_dataset)
    print(f"Processed {results['total_entries']} records")
    print(f"Inserted: {results['inserted']}")
    
    service.disconnect_database()


# Example 4: Selective Field Comparison
def example_selective_fields():
    """Example: Compare only specific fields"""
    
    engine = DeduplicationEngine(
        RedundancyConfig(strategy=RedundancyStrategy.EXACT_MATCH)
    )
    
    new_entry = {
        "name": "John Doe",
        "email": "john@example.com",
        "age": 30,
        "department": "Sales"
    }
    
    existing = [
        {
            "name": "John Doe",
            "email": "john@example.com",
            "age": 25,  # Different age
            "department": "Marketing"  # Different department
        }
    ]
    
    # Only compare name and email
    result = engine.analyze_redundancy(
        new_entry,
        existing,
        fields_to_check=["name", "email"]
    )
    
    print(f"Result: {result.classification}")  # Will be EXACT_DUPLICATE


# Example 5: Data Validation Before Processing
def example_data_validation():
    """Example: Validate data quality"""
    
    validator = DataValidator()
    
    entries = [
        {"name": "John", "email": "john@example.com"},  # Valid
        {"name": "Jane"},  # Missing email
        {"name": "", "email": "empty@example.com"},  # Empty name
    ]
    
    for entry in entries:
        result = validator.validate_entry(
            entry,
            required_fields=["name", "email"]
        )
        
        print(f"Entry: {entry}")
        print(f"  Valid: {result.is_valid}")
        print(f"  Quality: {result.quality_score:.2f}")
        if result.issues:
            print(f"  Issues: {result.issues}")
        print()


# Example 6: Batch Processing with Statistics
def example_batch_processing():
    """Example: Process large batches efficiently"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.COMPOSITE
        ),
        batch_size=100  # Process 100 at a time
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # Generate sample batch
    batch = [
        {
            "id": i,
            "name": f"Person {i % 10}",  # Some duplicates
            "email": f"person{i % 10}@example.com"
        }
        for i in range(500)
    ]
    
    results = service.ingest_data(batch)
    
    print(f"Total processed: {results['total_entries']}")
    print(f"Inserted: {results['inserted']}")
    print(f"Duplicates found: {results['duplicates']}")
    print(f"False positives: {results['false_positives']}")
    
    # Get statistics
    stats = service.get_statistics()
    print(f"Total entries in DB: {stats['total_entries']}")
    
    service.disconnect_database()


# Example 7: False Positive Detection
def example_false_positive_detection():
    """Example: Configure false positive detection"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.FUZZY_MATCH,
            similarity_threshold=0.85,
            enable_false_positive_detection=True,
            false_positive_threshold=0.95  # 95% confidence required before marking as duplicate
        )
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # Entry that might be false positive
    entry = {"name": "John", "email": "john@example.com"}
    result = service.process_entry(entry)
    
    if result.redundancy_analysis:
        print(f"Classification: {result.redundancy_analysis.classification}")
        print(f"Is False Positive: {result.redundancy_analysis.is_false_positive}")
        print(f"Should Insert: {result.should_insert}")
    
    service.disconnect_database()


# Example 8: Audit Trail and Logging
def example_audit_logging():
    """Example: Access audit logs"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="localhost",
            port=27017,
            database="redundancy_db"
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.COMPOSITE
        ),
        enable_audit_logging=True
    )
    
    service = DataRedundancyService(config)
    service.connect_database()
    
    # Process some entries
    service.ingest_data([{"name": "Test", "email": "test@example.com"}])
    
    # Get audit logs
    logs = service.get_audit_logs(limit=10)
    
    for log in logs:
        print(f"[{log['timestamp']}] {log['action']}: {log['result']}")
        if log['details']:
            print(f"  Details: {log['details']}")
    
    service.disconnect_database()


# Example 9: REST API Usage
def example_api_usage():
    """Example: Using the REST API"""
    
    import requests
    import json
    
    BASE_URL = "http://localhost:5000/api/v1"
    
    # Single entry ingestion
    single_entry = {
        "data": {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-0001"
        },
        "source": "external_api"
    }
    
    # Note: This is pseudo-code for documentation
    # Uncomment if API is running
    """
    response = requests.post(
        f"{BASE_URL}/data/ingest",
        json=single_entry
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Batch ingestion
    batch_data = {
        "entries": [
            {"name": "John", "email": "john@example.com"},
            {"name": "Jane", "email": "jane@example.com"}
        ]
    }
    
    response = requests.post(
        f"{BASE_URL}/data/ingest-batch",
        json=batch_data
    )
    print(f"Batch Result: {response.json()}")
    
    # Get statistics
    response = requests.get(f"{BASE_URL}/admin/statistics")
    print(f"Statistics: {response.json()}")
    
    # Health check
    response = requests.get(f"{BASE_URL}/admin/health")
    print(f"Health: {response.json()}")
    """


# Example 10: Custom Configuration for Production
def example_production_config():
    """Example: Production-grade configuration"""
    
    config = SystemConfig(
        db_config=DatabaseConfig(
            db_type=DatabaseType.MONGODB,
            host="prod-mongo.cloud.mongodb.com",
            port=27017,
            username="prod_user",
            password="secure_password",
            database="production_redundancy",
            timeout=30,
            max_connections=20
        ),
        redundancy_config=RedundancyConfig(
            strategy=RedundancyStrategy.COMPOSITE,
            similarity_threshold=0.90,  # Higher threshold for production
            enable_false_positive_detection=True,
            false_positive_threshold=0.98,  # Very strict
            check_field_names=["name", "email", "phone"]  # Only these fields
        ),
        batch_size=1000,  # Larger batches
        enable_caching=True,
        cache_ttl=7200,  # 2 hours
        enable_audit_logging=True,
        log_level="WARNING"  # Minimal logging in production
    )
    
    service = DataRedundancyService(config)
    print(f"Production service configured: {config.db_config.database}")


if __name__ == "__main__":
    print("Data Redundancy Removal System - Usage Examples\n")
    
    print("Available examples:")
    print("1. example_basic_mongodb()")
    print("2. example_fuzzy_matching()")
    print("3. example_hash_based()")
    print("4. example_selective_fields()")
    print("5. example_data_validation()")
    print("6. example_batch_processing()")
    print("7. example_false_positive_detection()")
    print("8. example_audit_logging()")
    print("9. example_api_usage()")
    print("10. example_production_config()")
    
    # Run example without database (just config)
    example_production_config()
