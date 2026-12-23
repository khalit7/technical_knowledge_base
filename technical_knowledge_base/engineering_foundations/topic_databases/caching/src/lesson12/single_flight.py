import asyncio

class SingleFlight:
    def __init__(self):
        self.running = {}                        # the notes: key -> the task that asks now

    async def ask(self, key, load):              # the task
        try:
            return await load(key)
        finally:
            del self.running[key]                # it ends: remove the note

    async def get(self, key, load):              # every request
        if key not in self.running:
            self.running[key] = asyncio.create_task(self.ask(key, load))
        return await asyncio.shield(self.running[key])
