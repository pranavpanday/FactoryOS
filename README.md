# FactoryOS 2.4.0 — CNC quoting & job tracking

FactoryOS turns a customer's STEP file into a priced, printable quotation, then tracks the accepted
order through production, inspection and shipping. It runs locally on Windows with Python. Quoting needs
**no internet connection and no API keys**: the 3D viewer and CAD measurement are bundled. The optional
**Drawing to CAD** section (Aurelius engine) uses the OpenAI API and needs internet.

## Install as a Windows desktop app (recommended)

You need Python 3.10 or newer from https://www.python.org/downloads/. During installation, tick
**"Add python.exe to PATH"**.

1. Extract the whole ZIP to a permanent folder you can write to, e.g. `C:\FactoryOS`. Don't use
   Program Files, and don't run the installer from inside the ZIP.
2. Double-click **Install FactoryOS.cmd**. It runs once and needs internet. It creates a private Python
   environment, installs the components, offers the optional built-in CAD builder for Drawing to CAD,
   and adds a **FactoryOS** icon to your desktop and Start menu.
3. From then on, **double-click FactoryOS on the desktop**.
   - FactoryOS opens in its own window, with no command prompt.
   - Closing the window shuts FactoryOS down.
   - Clicking the icon again while it's open opens another window.

Notes:
- The window uses Microsoft Edge (built into Windows 10/11) in app mode, or Chrome if Edge is missing.
  Printing quotes to PDF and downloads work as in a browser.
- Your records stay in the `data` folder inside the FactoryOS folder. If you move the folder, run
  **Install FactoryOS.cmd** again so the icon points to the new place.
- If FactoryOS does not open, the reason is written to `data\logs\factoryos.log`.
- To remove FactoryOS, double-click **Uninstall FactoryOS.cmd** (it deletes the shortcuts), then delete
  the folder. Back up `data` first if you want to keep your records.

## Install and run from the command line (alternative)

Requires Python 3.10 or newer. Open CMD in this folder (the one that contains `requirements.txt`):

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m uvicorn app.main:app
```

Open **http://127.0.0.1:8000**. On an empty database the dashboard offers **Load demo data**. First time? Open **Quick Guide** in the sidebar.

Next time, you only need:

```cmd
.venv\Scripts\activate.bat
python -m uvicorn app.main:app
```

To use an existing `data` folder from the earlier prototype, **back it up**, then copy it into this folder
before starting. It is migrated in place on first start (see *Upgrading* below).

## Drawing to CAD (Aurelius engine)

A separate section that turns a 2D engineering drawing into a 3D STEP model. It is the Aurelius desktop
app, rebuilt as a web page inside FactoryOS. The interpretation prompt, the JSON feature format, the
validation rules and the FreeCAD macro (`tools/build_model.FCMacro`) are unchanged.

1. **Drawing to CAD → Settings.**
   - Paste your OpenAI API key. It is held in server memory only and never written to disk, so re-enter
     it after restarting (or set the `OPENAI_API_KEY` environment variable before starting).
   - Check the vision model ID.
   - Optionally browse to `FreeCAD.exe`. FactoryOS runs `FreeCADCmd` next to it in the background.
2. **Upload** a single-page PDF, PNG, JPG or WEBP drawing.
3. **Generate 3D CAD.** The model reads the drawing and returns a feature list (boxes, cylinders,
   straight-edged extrusions; add or cut). If a dimension is missing it asks instead of guessing. Answer
   on the page (up to 4 rounds; type `unknown` if needed).
4. The solid is built and shown in 3D with its feature list.
   - Download STEP, FCStd (FreeCAD only) or the feature JSON.
   - **Add to Parts & CAD** puts the model into the parts library, where it is measured and can be
     quoted like any uploaded STEP file.

**CAD engine.** If a FreeCAD path is set, the original Aurelius macro runs through FreeCADCmd. Without
FreeCAD, a built-in OpenCASCADE builder with the same rules is used if `cadquery-ocp` is installed
(`python -m pip install cadquery-ocp`). On the saved Aurelius jobs, both engines give identical
volumes. If neither is available, the page tells you.

**Limits (same as Aurelius):**
- No fillets, arcs or splines; rounded ends must be built from cylinders.
- Single-page drawings only.
- The drawing is sent to OpenAI and each round is a billed API call.
- Verify every dimension against the drawing before quoting or manufacturing.
- If generation fails after the feature list was created, **Rebuild from saved feature list** retries the
  CAD build without another API call.

## CAM

The CAM section is a 3-axis and 5-axis CAM module that runs inside FactoryOS. Switch between
**3-axis** and **5-axis** at the top of CAM; each mode keeps its own tools, operations and machine.
- **3-axis:** facing, adaptive roughing, pocketing, contouring, drilling and 3D finishing, with stock
  simulation and a gouge check.
- **5-axis** (B/C trunnion, e.g. Haas UMC or DMG Mori DMU): 3+2 indexed operations from any tool axis plus
  simultaneous 5-axis finishing. Cutter, holder and spindle are checked against the part, the stock, the
  fixture and the table.
- Posts Fanuc or Haas G-code.
- A 5-axis program is labelled as such in FactoryOS. Quote it on a 5-axis machine; the demo data adds a
  DMU 50.

It runs entirely in the browser and works offline. CAM and the Digital Twin keep running in the
background while you use other sections: reopening either returns to exactly where you left it. CAM
only loads a part when you pick a different one.

1. On a part's page, click **Open in CAM**, or pick a part at the top of the **CAM** section. The part's
   STEP file opens in CAM. If the part already has a quote, CAM uses that quote's material to suggest
   feeds and speeds.
2. Set up stock, tools and operations in CAM, then click **Generate program**.
3. In the program column:
   - **Save to FactoryOS** stores the G-code and its simulated cycle time on the part (as rev 1, rev 2 …).
   - **Use in quote →** opens a new quote that uses that cycle time.
4. In the quote builder, **Cycle time from CAM** lists the part's saved programs. A selected program
   replaces the model's roughing and finishing estimate with the program time plus load/unload. The
   quote shows the program name as its cycle-time source, and a machinist override still takes priority.
5. The part page lists saved programs with G-code download.

**Review the operation list before you quote from CAM.** Its default operations include a full 3D
parallel finish with a 6 mm ball mill at a 0.5 mm stepover. That pass alone takes about 36 minutes on
the demo bracket, which a prismatic part does not need. Untuned CAM times can therefore come out far
above the model. A program that failed CAM's gouge check can be saved, but the quote warns about it.

## Digital Twin

A 3D simulation of the whole plant: RFQ, quote, stock rack, saw, fixturing, robot cell, CMM, finishing,
packing and shipping. It is fed **live, read-only** from FactoryOS:

- **Quote board.** The front-office board shows real open quotes: number, customer, part, material,
  cycle estimate, price and lead time.
- **Machining.** Real work orders that still need parts are queued onto the four Cell 1 machines,
  earliest due date first. Each machine card shows the work order it is cutting.
  - Finished orders (awaiting inspection or ready to ship) appear in the finishing and QA areas.
  - Rack bars carry your real stock lot codes.
- **Follow A New Part.** Picks a real work order. The traceability record shows its quote, PO, due date
  and progress. **Open In FactoryOS** jumps to that work order.
- **Refresh.** The twin checks FactoryOS every 15 seconds. New quotes, accepted quotes (new work
  orders), status changes and closed orders appear in the event log.
- **Simulated filler.** Machine motion and timing are simulated and compressed. If there isn't enough
  real work to keep every machine busy, idle machines run clearly labelled **SIM** orders. With no
  quotes or work orders at all, the twin runs its original fully simulated story.

The twin never creates or changes records. **Full screen** gives a presentation view, and **Restart
simulation** starts the shift again from the beginning.

## How a quote is calculated

Everything is deterministic and shown on screen. Nothing is hidden in a black box.

1. **Geometry.** When a STEP file is uploaded, the browser reads it with the bundled OpenCASCADE
   library and measures the envelope (X × Y × Z), solid volume and surface area. These match a CAD kernel
   to within about 0.1% on the samples. FreeCAD measurement and manual entry are optional alternatives.
2. **Stock.** Envelope + allowance per side → blank size → mass (density) → material cost (+ waste %).
3. **Cycle time per part.**
   - Roughing = (blank volume − part volume) ÷ material removal rate (cm³/min).
   - Finishing = surface area ÷ finishing rate (cm²/min).
   - Both are × tolerance factor × complexity factor, plus load/unload per setup.
   - A machinist's proven cycle time can override the model.
   - A saved CAM program for the part can replace the model estimate (see *CAM* above).
4. **One-time costs.** Setups × setup time × machine rate, CAM programming hours, first-article
   inspection and any finishing lot charge, spread across the quantity.
5. **Price** = unit cost ÷ (1 − margin), for every quantity break, with a lead time estimate.

Rates live in **Shop setup**: machine hourly rates and travels, material cost/kg and machining rates,
programming and inspection rates, waste %, and hours per day. The work-order page compares **quoted vs
actual** cycle time and unit cost, so you can tune the rates from real production.

## Workflow and rules the software enforces

Customer → STEP upload (auto-measured) → quote (draft) → sent → accepted → work order (WO) → material
issue → production log → inspection → shipment.

- A quote cannot be saved if the stock does not fit the chosen machine in any orientation.
- Only draft quotes can be edited. Sent quotes are locked; use **Duplicate** for a revision.
  Quotes expire after the validity period.
- Accepting a quote creates a work order carrying the quoted price, cycle time and cost.
- Good parts can't exceed the ordered quantity. Shipping requires inspected good parts and a passing
  *latest* measurement for every inspected feature, so a re-measure after rework supersedes a failure.
- Work-order status is derived from the records (Released → In production → Awaiting inspection →
  Ready to ship → Shipped). Hold and Cancel are explicit actions.
- Records with history are protected: customers, parts, machines, materials, stock lots and work orders
  that are referenced can't be deleted. Set machines and materials to inactive, or cancel work orders,
  instead.
- Every change is written to the **Activity** log.

## 10-minute demo script

1. **Dashboard** → *Load demo data*. KPIs: open pipeline, win rate, work in progress.
2. **Parts & CAD** → upload `samples\sensor-enclosure.step`. It is measured automatically. Rotate the
   3D model.
3. **Create quote** → pick *Falcon Drone Systems*. Show the price reacting live as you:
   - change the material to 7075, then stainless;
   - switch the finish to anodize;
   - set the tolerance to *Tight*;
   - enter a machinist cycle-time override.

   Point out the cost bar (material, machining, setup …) and the quantity breaks. Save.
4. **Mark as sent** → **Print / PDF**: the customer-facing quotation.
5. **Customer accepted…** → choose a quantity and enter a PO number. A work order is released.
6. **Work orders** → open the demo *Mounting bracket* order. Show quoted vs actual cycle time and unit
   cost. Try to ship before inspecting, then record a failing measurement: shipping is blocked. Record a
   passing re-measure, then ship.
7. **CAM** → pick *Mounting bracket* → **Generate program**.
   - Show the toolpaths, the stock simulation (Result view) and the gouge check.
   - **Save to FactoryOS**, then **Use in quote →**. The quote now prices from the simulated program and
     names it as the cycle-time source.
   - Before the demo, tune the operation list (for example, switch off the 3D finish for this prismatic
     part) so the time is realistic.
8. **Digital Twin** → the plant is running your real work orders.
   - Point out the live status line and the machine cards (WO numbers).
   - Click **Follow A New Part** to trace a real order from quote to shipping, then **Open In
     FactoryOS**.
   - Accept a quote in another window; within 15 seconds the twin logs the new work order.
9. **Activity**: a full audit trail.

## Upgrading from the earlier prototype

On first start with an old `data` folder:

- New columns are added to existing tables.
- Work orders get numbers (WO-YYYY-NNNN), and old statuses are mapped:
  - engineering review, approved and scheduled → *Released*;
  - rejected → *Cancelled*.
- Legacy production runs with counts are imported as production logs.
- Known material grades get realistic machining rates.
- The old provisional `quotes` table is left untouched but is not shown. Re-quote those jobs in the new
  quote builder.
- Old NC-review, purchasing, tool and plan tables are kept in the database but no longer used.

## Tests

```cmd
python -m pytest -q
```

Tests always use a temporary database; your `data` folder is never touched. Drawing to CAD tests replace the OpenAI call with a stand-in, so they are free and run offline. The browser test runs only if
Playwright is installed (`pip install playwright` then `python -m playwright install chromium`).
Otherwise it is skipped.

## Optional: FreeCAD measurement

Set `FREECAD_CMD` before starting, e.g.
`set "FREECAD_CMD=C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe"`.
A **Measure with FreeCAD** button then appears on each part page. It is not needed: browser measurement
covers the same data.

## Scope and limits

This is a single-shop local demo, not a hardened production system:

- There are no user accounts. Run it on your own machine (localhost) only.
- It uses SQLite.
- Quote cycle times come from a feature-agnostic model unless you attach a CAM program. Treat
  quotes as an estimator's starting point and review them before sending.
- CAM G-code is checked against the part model only. Clamps, vises, holders and machine travel are not
  modelled, so prove out every program on the machine (single block, reduced rapids).
- FactoryOS does not connect to or control machines. The Digital Twin is a simulation fed by FactoryOS
  records, not by machine data.

Third-party libraries in `app/static/vendor` keep their licenses: three.js (MIT), occt-import-js /
OpenCASCADE (LGPL) and Clipper (Boost). See the license files in that folder and the header of
`clipper.js`.
