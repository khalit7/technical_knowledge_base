"""Another painter, for one run: he asks back with a plain message, before there is any task."""
import painter
from a2a.helpers import get_message_text, new_text_message

class AsksFirst(painter.Painter):
    async def execute(self, context, queue):
        text = get_message_text(context.message).lower()
        if context.current_task is None and not any(h in text for h in painter.SKY):
            return await queue.enqueue_event(new_text_message("At which hour: noon, evening or night?", context_id=context.context_id))
        context.message.parts[0].text = "sky " + text       # he remembers that this conversation is about a sky
        await super().execute(context, queue)

painter.Painter = AsksFirst
