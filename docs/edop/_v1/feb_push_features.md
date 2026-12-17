# Feb push: features

*Started 2026-12-17. A running list of user-facing features for the February push. Design and
feasibility are not settled here; each item goes to Claude Code for a feasibility estimate
before a work order is written.*

*Items may be promoted here from `docs/_xfer/deferred_items_register.md` and from the tagged
items in the latest EDOPS v1 plan (currently `EDOPS v1 plan 03Dec.md`). A promoted item notes
its source here, and its source entry is marked "→ feb_push_features" and left in place.*

## 1. Save or copy a map

Let users save the map they have made, with its painted variable and outline, as an image, or
copy it to the clipboard to paste into an editor.

- Primary location: Dashboard Map tab. Other maps (Context, Similarity, Atlas, Explorer)
  may follow.
- Open questions: what the image includes beyond the canvas (legend, variable name,
  place/date, Level, attribution); download, clipboard, or both; how the map library
  supports export (e.g. a WebGL canvas needs `preserveDrawingBuffer` or an export on render).

## 2. Hold the zoom across polity time slices

Today, moving through a polity's time slices refits the map to each slice's extent (`_fitMap`).
A hold-zoom option would keep the extent fixed, so that changes in territory and in the
associated variables show against a constant frame.

- Motivation: the Northern Song series (961–1027 CE), and the triptych made from it, which has
  been effective in showing what EDOPS can do. Users following the Using EDOPS walkthrough
  should be able to produce something like it.
- Minimum: hold the zoom, so users can save each slice (via item 1) and compose a series
  themselves.
- Possible extension: built-in series or composite output (chosen slices side by side, with
  a shared extent and colour scale). This is a bigger step; Claude Code to assess what is
  feasible in reasonable time.
- Related: the Using EDOPS page (Polities walkthrough, step 7).
