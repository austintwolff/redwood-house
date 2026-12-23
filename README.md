# The Redwood House

A three-story redwood and stone house on a California hillside that you can walk through in your browser, on a computer or a phone.

**[Walk through it](https://austintwolff.github.io/redwood-house/)**

![The house on its hillside](cover.jpg)

There's a dog called Queso who fetches, a cat called Nemo who doesn't, a garden pond with koi, a wine cellar, a wood shop, four guitars you can strum, and 44 small things to find. One of the books in the study isn't a book.

## Getting around

| | Computer | Phone |
|---|---|---|
| Look | Mouse | Drag |
| Walk | W A S D, or the arrow keys | Tap the floor, or put your left thumb in the lower corner |
| The whole house from outside | V, then drag and scroll | House, then drag and pinch |
| Look closer, or use something | E, or click it | Tap it |
| Rooms | M | Rooms |
| Evening light | N | Evening |
| Guided tour | T | Tour |

On an iPhone, choose **Share**, then **Add to Home Screen** to open it full screen.

## How it's made

The house is a Python script that Blender runs from top to bottom. The light is worked out once, painted onto every surface, and shown in the page with [three.js](https://threejs.org). The fire, the water, the birds and all the music are made by code as you walk. Queso and Nemo are sculpted by code too, with bones, fur and minds of their own.

- `source/kit.py` and `source/details.py` make the things: stone, oak, a sofa, a jukebox
- `source/nature.py` grows the plants and trees
- `source/queso.py`, `source/tabby.py` and `source/beasts.py` sculpt the dog and the cat, and `source/pets.py` makes their things
- `source/house.py` builds the house and its hillside, and `source/rooms.py` furnishes it
- `source/check.py` measures the stairs and walks to every room, and `source/pokes.py` makes sure the hill stays outside
- `source/web.py` works out the light and the walking map
- `source/walk/` is the page itself

The source is there to read. To rebuild from scratch you'd need Blender 5.3, three.js 0.182, the view made by `valley.py`, and the pictures from `full/` in a `pictures/` folder beside the scripts.

It's a design model, not a construction document.

## Credits

The music is Satie's *Gymnopédie No. 1*, Bach's Prelude in C and Joplin's *The Entertainer*, all in the public domain and played by the page itself, plus one original piece. There are no recordings.

The paintings are by Albert Bierstadt (1830–1902) and are in the public domain, from Wikimedia Commons. The photographs are the owner's own; please don't reuse them. three.js is used under the MIT licence (`three-LICENSE.txt`).
