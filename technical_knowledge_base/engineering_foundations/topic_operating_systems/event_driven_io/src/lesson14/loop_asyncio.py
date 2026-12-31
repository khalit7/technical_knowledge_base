import asyncio

async def serve(reader, writer):
    while line := await reader.readline():
        print(line.decode(), end="")
    writer.close()

async def main():
    server = await asyncio.start_server(serve, "127.0.0.1", 5000)
    await server.serve_forever()

asyncio.run(main())
