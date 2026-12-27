"""The list of pictures."""

PLACES = {}


def place(n):
    def add(f):
        PLACES[n] = f
        return f
    return add


class Shot:
    """A scene, and pixels(px): what is drawn on it by hand afterwards."""

    def __init__(self, scene, pixels=None):
        self.scene, self.pixels = scene, pixels
