# The harbour

The new Tidewright portfolio, still a test page. It isn't linked from the live site and search engines are asked to skip it.

- Seven boats each carry a finished project. Scrolling brings the tide in and walks along the quay.
- Tapping what is on deck does something. "Open the site" opens the real project.
- At the slipway a visitor builds a boat, and sending it sends the enquiry through the same service as the live site.
- The project list reads the same admin page as the live site. The boats themselves are set in `source/js/fleet.js`.
- Five sites for real businesses are always left out (`HELD` in `source/js/fleet.js`) until their owners agree in writing.
- Without 3D, the page shows pictures instead. Add `?flat` to the address to see that. `?lang=zh` opens it in Chinese.

## How it was made

Everything was modelled in Blender from the scripts in `source/blender`. `bake.py` works out the bounced light (`tub`, `barge`, `bay`, `slip`, `sand`), `pack.mjs` shrinks the models, and `source/js` draws them with three.js. Run `npm install` and `sh build.sh` in the source folder to test and bundle; `dev/flow.py` tries the whole visit without sending an enquiry.

Lettering: Alumni Sans, Familjen Grotesk, Archivo, Anybody, Jost, Fusion Pixel and The Core's display face, under the SIL Open Font Licence (`fonts/`). three.js and meshoptimizer are under the MIT licence (`LICENCES.txt`).

The brands, people and prices on the project sites are invented.
