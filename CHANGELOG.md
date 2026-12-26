# Changelog

## 2.4.0 — 5-axis CAM
- The CAM section is replaced by the new CAM with **3-axis** and **5-axis** modes, switched at the top
  of CAM. Each mode keeps its own tools, operations and machine settings.
- 5-axis targets B/C trunnion machines (Haas UMC, DMG Mori DMU):
  - 3+2 indexed facing, roughing, pocketing, contouring and drilling from any tool axis;
  - simultaneous 5-axis parallel finishing;
  - a collision check of cutter, shank, holder and spindle against the part, in-process stock, fixture
    and table;
  - Haas NGC (UMC) and Fanuc 31i-B5 posts.
- Same FactoryOS treatment as before, in both modes:
  - the FactoryOS look, and it works offline;
  - opens parts from Parts & CAD;
  - **Save to FactoryOS** and **Use in quote →** work in both modes, and keeps its state when you leave;
  - stops drawing while hidden.
- Saved 5-axis programs list each operation's setup (e.g. "3+2 B35.0 C180.0" or "simultaneous 5-axis"),
  and CAM reminds you to quote them on a 5-axis machine.
- Demo data adds a 5-axis machine, **DMU 50 · 5-axis** (the one in the Digital Twin), at 140/h.
- A failed CAM check is now called a "gouge and collision check" failure in quotes.
- CAM settings start fresh: the new CAM uses its own browser storage, so settings saved in the old CAM
  are not carried over.

## 2.3.3 — New Digital Twin
- The Digital Twin is replaced by the new plant model: a 5-axis mill (5AX-01), a lathe (LTH-01), CMM
  inspection and finishing, with an office quote board showing the current and previous quote.
- It has the same FactoryOS treatment as before:
  - it works offline and uses the FactoryOS look;
  - it is read-only and live from FactoryOS, refreshing every 15 seconds;
  - it keeps its state when you leave the page, and skips drawing while hidden;
  - the title panel is removed;
  - "Open In FactoryOS" jumps to the work order.
- Real work orders are routed by part type. Round parts (bushings, shafts, flanges, sleeves, pins and
  similar) go to the lathe, and everything else goes to the mill. Idle machines run labelled SIM orders.
- Real stock lot codes appear on the material rack, and prices on the quote board use the shop currency.

## 2.3.2 — Quick Guide and title-case headers
- Digital Twin: removed the title panel ("Digital Twin Of The Factory", shift clock and live-sync line) from
  the 3D view. The FactoryOS page header already names the section. The page description is now "The
  plant animated from FactoryOS quotes and work orders."
- New **Quick Guide** section for first-time users. It has six getting-started steps that tick
  themselves off as you complete them, a card for every section, how a price is built, the rules
  FactoryOS enforces and practical notes. The dashboard's welcome card links to it.
- All headers use title case (the first letter of every word capital): sidebar sections, page titles,
  panel headings, tabs, dialog titles, KPI labels, table column headings and the printed quote. For
  example, "Work orders" is now "Work Orders". Buttons and sentences stay in sentence case.

## 2.3.1 — modules keep their state
- CAM and Digital Twin no longer start over each time you open them. Each module is created once and
  kept running in the background while you use the rest of FactoryOS, so CAM keeps its part, settings
  and generated program, and the twin keeps its simulation, followed part and event log.
- CAM loads a new part only when you choose a different one, even after you open another file or the
  sample inside it. The sidebar link returns to whatever is open.
- New **Restart simulation** button on the Digital Twin page.
- Hidden modules stop drawing: the twin keeps simulating in the background but skips its 3D rendering,
  and CAM stops redrawing, so keeping them alive doesn't slow the rest of FactoryOS.
- The CAM module is now just called **CAM** everywhere (no "Kerf" branding).

## 2.3.0 — CAM and Digital Twin
- **CAM section**: a 3-axis CAM module, restyled to FactoryOS.
  - Open any part from Parts & CAD; the material is taken from the part's quote.
  - Save posted Fanuc/Haas programs to the part. G-code is stored under `data/cam/` and listed on the
    part page.
  - **Use in quote** prices a quote from the program's simulated cycle time, labelled with the program
    name.
  - G-code downloads work outside the original artifact runtime.
- **Digital Twin section**: the plant simulation restyled to FactoryOS and driven live (read-only) by
  FactoryOS data.
  - Real quotes appear on the quote board; real work orders run on the Cell 1 machines and in the
    traceability record; real stock lot codes appear on the rack.
  - It refreshes every 15 seconds and logs new and accepted quotes and work-order changes.
  - Idle machines run labelled SIM orders. "Open In FactoryOS" links back to the work order.
- New API endpoints: `/api/twin/state`, `/api/parts/{id}/cam`, `/api/cam/{id}` (+ `/file`). Quotes accept
  `cam_program_id`.
- Both modules work offline: three.js 0.160 (ES modules) and Clipper are bundled, and Google Fonts are
  replaced by the FactoryOS font stack.
- Demo data now includes two more work orders on the shop floor (one in production, one released).

## 2.2.1 — installer fix
- Install FactoryOS.cmd no longer relies on the Windows `where` command, which failed on some PCs and
  made the installer report "Python is not installed". It now runs each candidate Python directly (py
  launcher, python, python.org and Anaconda/Miniconda install folders), prints the one it uses, and
  offers to install Python 3.12 with winget when none is found.

## 2.2.0 — Windows desktop app
- **Install FactoryOS.cmd** sets up a private Python environment and creates FactoryOS desktop and Start
  menu shortcuts with the FactoryOS ◆ icon.
- Double-clicking the icon starts FactoryOS silently and opens it in its own window (Edge/Chrome app
  mode, separate profile). Closing the window stops the server; a second click reuses the running
  instance.
- Startup errors show a message box and are logged to `data/logs/factoryos.log`.
- Favicon and window icon use the FactoryOS diamond. **Uninstall FactoryOS.cmd** removes the shortcuts.

## 2.1.0 — Drawing to CAD (Aurelius)
- New **Drawing to CAD** section: the Aurelius drawing-to-3D workflow as a FactoryOS page in the same
  purple theme (source drawing, 3D model, stage progress, clarification questions, feature list).
- Same prompt, JSON schema, validation and FreeCAD macro as Aurelius. Jobs, answers and generated files
  are stored under `data/drawings/`.
- Built-in OpenCASCADE builder when FreeCAD isn't configured; volumes match FreeCAD on saved jobs.
- Generated models can be added to Parts & CAD and quoted.
- The API key stays in server memory only, as in Aurelius.

## 2.0.0 — quoting rebuild

**Fixed (from the 1.0 preview)**
- The page duplicated a `const` declaration across 7 script blocks, so 6 of them never ran. Customers,
  Quality, Inventory, Production, Shipping, the 3D viewer and several delete buttons did nothing. The
  frontend is rewritten as one script (`app/static/app.js`) and checked in a real browser with zero page
  errors.
- Shipping could be recorded for parts that were never produced. It now requires inspected good parts.
- Deleting a work order with issued material returned a 500 error. It is now refused with a clear message.
- Production records could be deleted freely, undoing traceability. They are now locked once parts have
  shipped.
- Running `pytest` wrote test records into the real `data` folder. Tests now always use a temporary
  database.
- The 3D viewer needed the internet (CDN). Libraries are now bundled, and `.js`/`.wasm` MIME types are
  fixed for Windows.

**New**
- Automatic STEP measurement (envelope, volume, surface area) in the browser.
- Transparent quote engine:
  - stock sizing and material cost;
  - roughing and finishing time;
  - tolerance, complexity and finish options;
  - setup and programming spread across quantity;
  - margin, lead time and up to 8 quantity breaks.
- Live quote builder, quote lifecycle (draft / sent / accepted / declined / expired), revisions via
  duplicate, and a printable quotation (PDF via the browser).
- Work orders created from accepted quotes:
  - status derived from production, inspection and shipping records;
  - quoted vs actual cycle time and unit cost;
  - hold and cancel.
- Customers linked to quotes and work orders. Shop settings (name, currency, rates, terms).
- Demo data with 4 sample STEP parts, plus a reset option.
- In-place migration of earlier databases.

**Removed from the UI**
- Experimental FreeCAD CAM facing, the conceptual facing preview, the cutting-tool library, the NC review
  register, purchasing requests and manual machine status logs. Their old tables stay in the database.
