"""
pixelstrip simulation thingy
"""

from pyray import *
import math
import time
import os

os.makedirs("sim-screenshots/", exist_ok=True)
os.chdir("sim-screenshots/")

pixel_width = 50
pixel_height = 50

should_draw_fps = True
recording = False
sim = True # used for if you wanna detect if you are in a simulation

init_window(pixel_width*8, pixel_height*8, "hi world")

class PixelStrip:
	
	pixels: list[tuple[int]] = []
	_animation: Animation

	width: int
	height: int

	frame: int = 0

	CLEAR = (0, 0, 0, 0)

	def __init__(self, width, height):
		self.width = width
		self.height = height

		# to simulate the self.clear() calling self.show() workaround
		class Neopixel:
			def fill(_self, color):
				self.fill(color)

		self.npxl = Neopixel()
		

		set_window_size(pixel_width*width, pixel_height*height)

		self.clear()

	def _clear(self):
		self.fill(self.CLEAR)
	
	def fill(self, color):
		if len(self.pixels) != self.width * self.height:
			self.pixels = []
			for i in range(self.width * self.height):
				self.pixels.append(color)
		else:
			for i in range(len(self.pixels)):
				self.pixels[i] = color
	
	def clear(self):
		self._clear()
		# dumb way to simulate the flickering of self.clear()
		time.sleep(0.1)
		self.show()
	
	@staticmethod
	def fix_color(color: tuple[float]):
		fix: function = lambda x: min(math.floor(x),255)
		return (fix(color[0]), fix(color[1]), fix(color[2]), fix(abs(255-color[3])) if len(color)>3 else 255)
	
	def show(self):
		if window_should_close():
			close_window()
			return
		begin_drawing()
		clear_background(BLACK)

		for x in range(self.width):
			for y in range(self.height):
				# print(x*pixel_width, y*pixel_height, pixel_width, pixel_height, Pixelstrip.fix_color(self[x,y]))
				if self[x,y]!=(0,0,0,0):
					draw_rectangle(x*pixel_width, y*pixel_height, pixel_width, pixel_height, PixelStrip.fix_color(self[x,y]))
	
		if should_draw_fps:
			draw_fps(1,1)
	
		end_drawing()
		if recording:
			take_screenshot(f"scr-{self.frame}.png")
		self.frame += 1

	def __len__(self):
		return len(self.pixels)

	def __getitem__(self, index):
		if type(index) is tuple:
			nn = self._translate_pixel(index[0], index[1])
		else:
			nn = index
		return self.pixels[nn] 

	def __setitem__(self, index, color):
		if type(index) is tuple:
			nn = self._translate_pixel(index[0], index[1])
		else:
			nn = index
		if nn >= 0 and nn < len(self):
			self.pixels[nn] = color

	def _translate_pixel(self, x, y):
		xx = x
		yy = y

		if xx % 2 == 1:
			yy = self.height - (yy + 1)

		return xx * self.height + yy

	@property
	def animation(self):
		return self._animation

	@animation.setter
	def animation(self, anim):
		self._animation = anim
		if self._animation is not None:
			self._animation.reset(self)
			set_window_title(self._animation.__class__.__name__+".py")
		else:
			self.clear()

	def draw(self):
		self._animation.draw(self, 0) # i aint doing delta_time

def current_time():
	return time.monotonic()

class Animation:
	"""
	Base class for all animations.
	"""

	def __init__(self, name=None):
		self._param = None
		self._timeout = None
		self._name = name

	def __repr__(self):
		t = self.__class__.__name__
		n = "" if self._name is None else self._name
		return "{}({})".format(t, n)

	def __str__(self):
		t = self.__class__.__name__
		return t if self._name is None else self._name

	def reset(self, strip):
		"""
		Reset this animation for the given pixel strip.
		"""
		pass

	def draw(self, strip, delta_time):
		"""
		Draw one cycle of this animation against the given pixel strip.
		The delta_time is the number of seconds since the last draw call.
		"""
		pass

	@property
	def param(self):
		return self._param
	
	@param.setter
	def param(self, p):
		self._param = p

	@param.setter
	def param(self, p):
		self._param = p

	@property
	def timeout(self):
		return self._timeout

	@timeout.setter
	def timeout(self, t):
		"""
		Set or reset a timeout (in seconds) on this PixelStrip.
		Setting with None cancels the timeout.
		"""
		if t < 0 or t is None:
			self._timeout = None
		else:
			self._timeout = current_time() + t

	def is_timed_out(self):
		"""
		Determine if the timeout has been reached.
		"""
		if self._timeout is None:
			return False
		else:
			return current_time() >= self._timeout
