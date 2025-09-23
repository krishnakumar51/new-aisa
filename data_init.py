import asyncio
from app.database.database_manager import DatabaseManager

async def initialize_databases():
    print("🔄 Initializing AISA databases...")

    db_path_main = "./runtime/databases/main.db"
    db_manager = DatabaseManager(db_path_main)
    result_main = await db_manager.initialize_database()
    
    print(f"Main DB initialization result: {result_main}")

    print("Databases initialized successfully.")

if __name__ == "__main__":
    asyncio.run(initialize_databases())
