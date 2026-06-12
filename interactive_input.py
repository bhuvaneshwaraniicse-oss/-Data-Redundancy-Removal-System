"""
Interactive Data Input for Redundancy System
"""
from src.database.service import DataRedundancyService
from config.config import DEFAULT_CONFIG

def get_user_input():
    """Get data from user"""
    print("\n" + "="*60)
    print("DATA REDUNDANCY REMOVAL SYSTEM - Interactive Input")
    print("="*60)
    
    entries = []
    
    print("\n📝 Enter data entries (leave name empty to finish):")
    print("-" * 60)
    
    count = 1
    while True:
        print(f"\n[Entry {count}]")
        
        name = input("Name (or press Enter to stop): ").strip()
        if not name:
            break
        
        email = input("Email: ").strip()
        phone = input("Phone (optional): ").strip()
        
        entry = {"name": name, "email": email}
        if phone:
            entry["phone"] = phone
        
        entries.append(entry)
        count += 1
    
    return entries

def display_results(results):
    """Display results nicely"""
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)
    print(f"📊 Total entries processed:  {results['total_entries']}")
    print(f"✅ Inserted (Unique):        {results['inserted']}")
    print(f"❌ Rejected (Duplicates):    {results['rejected']}")
    print(f"🔍 Duplicates found:         {results['duplicates']}")
    print(f"⚠️  False positives:         {results['false_positives']}")
    
    if results['inserted_ids']:
        print(f"\n📝 Inserted IDs:")
        for id in results['inserted_ids']:
            print(f"   - {id}")
    
    print("="*60 + "\n")

def main():
    """Main function"""
    try:
        # Get user input
        entries = get_user_input()
        
        if not entries:
            print("\n❌ No entries provided. Exiting.")
            return
        
        print(f"\n⏳ Processing {len(entries)} entries...")
        
        # Initialize service
        service = DataRedundancyService(DEFAULT_CONFIG)
        
        # Connect to database
        if not service.connect_database():
            print("❌ Failed to connect to database")
            return
        
        print("✅ Connected to MongoDB")
        
        # Process data
        results = service.ingest_data(entries)
        
        # Display results
        display_results(results)
        
        # Disconnect
        service.disconnect_database()
        print("✅ Disconnected from database")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
