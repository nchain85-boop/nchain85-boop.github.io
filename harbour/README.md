# The harbour

The Tidewright portfolio, live since 24 December 2026. The page is `index.html` at the top of the site; everything it loads is in this folder. `deploy.sh` writes both, so edit `source/index.html`, not the top one. The portfolio before this is in the history at commit `9bd4a19`.

- Seven boats each carry a finished project. Scrolling brings the tide in and walks along the quay.
- Scrolling is also one day: dawn at the top, a rainy night by the last boats, morning again when a boat launches. The hours are in `source/js/day.js`. A cat follows along (`life.js`, `rig.js`) and people work on the quay.
- Sound is off until tapped, and is made in the browser (`sound.js`), so there are no recordings to license.
- Tapping what is on deck does something. "Open the site" opens the real project.
- At the slipway a visitor builds a boat, and sending it sends the enquiry through the same service as before (admin.html).
- The project list reads the same admin page as the live site. The boats themselves are set in `source/js/fleet.js`.
- Five sites for real businesses are always left out (`HELD` in `source/js/fleet.js`) until their owners agree in writing.
- Without 3D, the page shows pictures instead. Add `?flat` to the address to see that. `?lang=zh` opens it in Chinese.

## Stepping aboard, and things to find

Every boat can be boarded. Night Shift is a shop you walk into (next paragraph). The other six are things to work on: decorate the Fresh Coat cake, cover a shift, furnish the Halfwall flat, sit in a seat at The Core, type on the Keycraft keyboard, and specify a Wideshade lamp. Each ends in the slip the owner would get. The prices and rules match the real sites and live in `js/rooms-data.js`, which the tests check. `js/rooms.js` moves the camera and the models, `js/room-page.js` holds the panel and its words in both languages, and `js/keys.js` makes the key sounds. What a visitor makes stays on the boat until they leave the page. The extra models are `tops`, `fit` and `shades` in `blender/small.py` (bake with `python bake.py small 0 32 tops`, then `node pack.mjs tops`). Checks: `dev/rooms.py` and `dev/deskkeys.py`.

Night Shift has an inside. Tap the shop or press "Step aboard", take things off the shelves, pay, and get a receipt. The goods and prices match the real Night Shift site, and `js/aboard.js` holds them. Sending an enquiry sends the visitor's boat out past the whole fleet. There are three secrets: stroke the cat three times quickly, take the cat food, and tap the water five times quickly.

## How it was made

Everything was modelled in Blender from the scripts in `source/blender`. `bake.py` works out the bounced light (`tub`, `barge`, `bay`, `slip`, `sand`), `pack.mjs` shrinks the models, and `source/js` draws them with three.js. Run `npm install` and `sh build.sh` in the source folder to test and bundle; `dev/flow.py` tries the whole visit without sending an enquiry.

Lettering: Alumni Sans, Familjen Grotesk, Archivo, Anybody, Jost, Fusion Pixel and The Core's display face, under the SIL Open Font Licence (`fonts/`). three.js and meshoptimizer are under the MIT licence (`LICENCES.txt`).

The brands, people and prices on the project sites are invented.

## The owner's side, how it was made, and the seasons
- **Owner's side** (`js/owner.js`, `js/stand.js`, model `desk`): after an order on any boat, "See the owner's side" walks the view round onto the quay, where a stand with a screen shows the same order as the owner gets it. Every boat's colours, words, steps and drawing are in `OWNER`. The screen is a 1280 by 960 canvas; its words are also written out for screen readers in `#ow-read`.
- **How it was made** (`js/peel-page.js`, `js/edges.js`, `peel` and `drawEdges` in `js/world.js`): left of the line is finished, then clay, then the edges of the models. The number of triangles is what is being drawn at that moment.
- **Seasons** (`js/season.js`, models `tree` and `season` from `blender/seasons.py`): chosen by the visitor's date, or by the four buttons, or `?season=winter` in the address. Snow lies wherever a mesh has `uSnowy`.
- Checks: `dev/owner.py`, `dev/ownerkeys.py`, `dev/peel.py`, `dev/seasons.py`.
- Bakes: `python3 bake.py small 0 32 desk` (then `tree`, `season`), and `node pack.mjs` for each.
