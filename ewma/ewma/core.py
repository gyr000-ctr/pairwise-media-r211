"""ewma"""

import math


class EwmaBias:
    def __init__(self):
        raise NotImplementedError

    def run(self, arg):
        raise NotImplementedError

    def cost(self):
        raise NotImplementedError
