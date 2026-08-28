import asyncio
from app.db.database import SessionLocal
from app.api.analysis import trigger_extraction
from app.db.models import ContractVersion

async def main():
    db = SessionLocal()
    try:
        # Get first version id
        version = db.query(ContractVersion).first()
        if version:
            print(f"Testing extraction for {version.id}")
            res = await trigger_extraction(version.id, db)
            print("Success:", res)
        else:
            print("No versions found.")
    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(main())
