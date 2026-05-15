# pixelstrip-sim

## Usage:

1. get the code
2. get raylib for python `pip install raylib`
3. put it in the same folder as your lights code
4. get rid of all the arguments in your `PixelStrip` initializer besides the width and height (or make a PR to add the args and get rid of this step)
5. run it!!! (hopefully you don't use delta time because I haven't implmented it)

## Example:
```python
import pixelstrip
import random
import math
from colors import *

width = 8
height = 8
pixels = width*height

class FancyAnimation(pixelstrip.Animation):

	FPS: int = 60

	def __init__(self):
		pixelstrip.Animation.__init__(self)
		self.x = 0

	def reset(self, matrix):
		self.timeout = 1 / self.FPS
		matrix.clear()

	def draw(self, matrix, _delta_time):
		if self.is_timed_out():
			self.timeout = 1 / self.FPS

			matrix[self.x%pixels] = BLUE
			matrix[(self.x-1)%pixels] = BLACK

			matrix.show()
			self.x+=1


if __name__ == "__main__":
    matrix = pixelstrip.PixelStrip(width=width, height=height)
    matrix.animation = FancyAnimation()
    while True:
        matrix.draw()

```
