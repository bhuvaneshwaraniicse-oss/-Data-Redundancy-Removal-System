"""
Main entry point for Data Redundancy Removal System
"""
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.database.service import DataRedundancyService
from config.config import load_config_from_env, DEFAULT_CONFIG


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def main():
    """Main entry point"""
    
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting Data Redundancy Removal System...")
    
    # Load configuration
    try:
        config = load_config_from_env()
        logger.info(f"Configuration loaded: {config.db_config.db_type.value}")
    except Exception as e:
        logger.warning(f"Could not load configuration from environment: {e}")
        logger.info("Using default configuration")
        config = DEFAULT_CONFIG
    
    # Initialize service
    try:
        service = DataRedundancyService(config)
        logger.info("Service initialized")
        
        # Connect to database
        if service.connect_database():
            logger.info("Database connection successful")
        else:
            logger.error("Failed to connect to database")
            return 1
        
        # Sample data
        sample_data = [
            {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+1-555-0001",
                "address": "123 Main St, Anytown, USA"
            },
            {
                "name": "John Doe",
                "email": "john@example.com",
                "phone": "+1-555-0001",
                "address": "123 Main St, Anytown, USA"
            },  # Exact duplicate
            {
                "name": "john doe",
                "email": "john@example.com",
                "phone": "555-0001",
                "address": "123 main st, anytown, usa"
            },  # Fuzzy duplicate
            {
                "name": "Jane Smith",
                "email": "jane@example.com",
                "phone": "+1-555-0002",
                "address": "456 Oak Ave, Somewhere, USA"
            }  # Unique
        ]
        
        logger.info("Processing sample data...")
        
        # Process entries
        results = service.ingest_data(sample_data)
        
        logger.info(f"Processing complete:")
        logger.info(f"  Total entries: {results['total_entries']}")
        logger.info(f"  Inserted: {results['inserted']}")
        logger.info(f"  Rejected: {results['rejected']}")
        logger.info(f"  Duplicates found: {results['duplicates']}")
        logger.info(f"  False positives: {results['false_positives']}")
        
        # Get statistics
        stats = service.get_statistics()
        logger.info(f"Statistics: {stats}")
        
        # Cleanup
        service.disconnect_database()
        logger.info("System shutdown complete")
        
        return 0
        
    except Exception as e:
        logger.error(f"Error in main: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
