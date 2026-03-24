import asyncio
from server import setup_and_run_server

async def main():
    webcam_id = 0
    await setup_and_run_server("localhost", 12345, webcam_id)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Serveur arrete")
