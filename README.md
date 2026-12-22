# The Redwood House

A three-story redwood and stone house on a California hillside that you can walk through in your browser, on a computer or a phone.

**[Walk through it](https://austintwolff.github.io/redwood-house/)**

![The pool terrace in the evening](cover.jpg)

## Getting around

| | Computer | Phone |
|---|---|---|
| Look | Mouse | Drag |
| Walk | W A S D, or the arrow keys | Tap the floor, or put your left thumb in the lower corner |
| Rooms | M | Rooms |
| Evening light | N | Evening |
| Guided tour | T | Tour |

On an iPhone, choose **Share**, then **Add to Home Screen** to open it full screen.

## How it's made

The house is a Python script that Blender runs from top to bottom. The light is worked out once, painted onto every surface, and shown in the page with [three.js](https://threejs.org). The fire, water, crickets and records are all made by code as you walk.

- `source/kit.py` makes the things: stone, oak, a sofa, a fern, a redwood
- `source/house.py` puts them in place
- `source/check.py` measures the stairs and walks to every room
- `source/web.py` works out the light and the walking map
- `source/walk/` is the page itself

The source is there to read. To rebuild from scratch you'd need Blender 5.3, three.js 0.182, the view made by `valley.py`, and the pictures from `full/` in a `pictures/` folder beside the scripts.

It's a design model, not a construction document.

## Credits

The paintings are by Albert Bierstadt (1830–1902) and are in the public domain, from Wikimedia Commons. The photographs are the owner's own; please don't reuse them. three.js is used under the MIT licence (`three-LICENSE.txt`).
