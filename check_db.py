import asyncio
import asyncpg


async def check():
    try:
        conn = await asyncpg.connect('postgresql://postgres@localhost:5432/postgres')
        print("Connected as postgres superuser")
        rows = await conn.fetch("SELECT usename FROM pg_user")
        print("Users:", [r['usename'] for r in rows])
        dbs = await conn.fetch("SELECT datname FROM pg_database")
        print("Databases:", [r['datname'] for r in dbs])
        await conn.close()
    except Exception as e:
        print(f"ERROR: {e}")


asyncio.run(check())
