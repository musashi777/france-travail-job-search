import asyncio
from server import help_offres

async def main():
    help_info = await help_offres()
    print(help_info)

if __name__ == "__main__":
    asyncio.run(main())
