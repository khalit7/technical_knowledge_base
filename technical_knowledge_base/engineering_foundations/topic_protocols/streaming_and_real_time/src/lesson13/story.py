"""The longer answer of this lesson, and its word pieces as the model stand-in writes them (one word each, with the space in front)."""
import re
STORY = ('The sky is blue because sunlight is made of many colours, and the air sends the blue part in all directions, much more than the red part. '
         'So wherever you look, some blue light comes to your eye. In the evening the light has a longer way through the air. Most of the blue is lost on the way, '
         'and what is left is orange and red. On the moon there is no air. There the sky is black, even at noon, and the stars can be seen beside the sun. '
         'On Mars the air is thin and full of dust, so the day is yellow and brown, and the evening is blue.')
PIECES = re.findall(r' ?\S+', STORY)
