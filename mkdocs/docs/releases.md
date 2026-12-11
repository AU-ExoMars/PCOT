# Releases

Releases are named after 
[Megalithic sites in the UK](https://m.megalithic.co.uk/asb_mapsquare.php)
running through letters of the alphabet and roughly south to north, trying to
stick with more memorable names. For a very minor release, we sometimes
don't change the letter.

For fun I've added Google Maps and NLS references to each site and a little
bit of info. You can look them up on the Megalithic Portal for more.


## Production releases

## 1.1.0 2026-12-11 MEXICO CROSS

**Upgrading from 1.0.0 LITTLE DENNIS in a repository install (i.e. cloned from github, not installed via Pypi):** this release uses newer versions of several
packages, including PySide6 and NumPy, so `git pull` is not enough - you also need
`poetry install`. Remove the old PySide6 packages first, or Poetry may leave PySide6 broken
and PCOT won't start:

```shell
pip uninstall -y PySide6 PySide6_Essentials PySide6_Addons PySide6_Pdf PySide6_WebEngine shiboken6
poetry install
```

If you still have problems, delete the Conda environment and create it again. See
[Updating PCOT](gettingstarted/installrun.md#updating-pcot) for details.

Changes

* Images can now carry per-band *ancillary data*, such as exposure time. Multifile inputs read it
from "sidecar" files next to each band's image file (currently AUPE's `.png.xml` files), and ENVI
and PDS4 inputs read it from the files themselves. The new `exposure()` function gives each band's
exposure time in seconds, so `a/exposure(a)` normalises an image for exposure - but ENVI and PDS4
images are usually already normalised, so take care. Ancillary data is kept by operations which
don't change pixel values (such as cropping and band selection) and dropped by those which do.
ENVI files written by earlier versions of PCOT contain placeholder exposure times of 0.01s, which
will be read as real - don't rely on `exposure()` for those files. Plugins can add loaders for
other sidecar formats with `add_multifile_sidecar_loader()` (in `pcot.ancillary.multifile`), and
can put them ahead of the built-in loaders with `first=True`. AUPE sidecars also give each band's
filter, which is used when the filename doesn't match the filter pattern - so files whose names say
nothing about the filter can still be loaded. The filename takes priority, with a warning if the two
disagree.
* Documents now record each input's method by name rather than by position, so they still load
if input methods are added, removed or reordered in future versions. **Documents saved with this
version cannot be opened by earlier versions.**
* The sources of an ROI now appear in every band of the image it is applied to by the ROI nodes,
`roiexpr`, `roidq` and `inset`, so data derived from an ROI can be traced back to where the ROI came from.
Previously these sources could be lost further down the graph - for example, an ROI made by `roidq`
from band R and used in a calculation on band G gave a result whose sources were only G (Issue #68). For plugin authors: an image `Datum` now always
takes its sources from its `ImageCube`, and creating one with different sources is an error - set
`img.sources` before wrapping the image instead.
* Fixed a bug where a painted ROI in a `roiexpr` node was loaded with a corrupted bounding box, so
that saving the document again failed and **destroyed the file**. Documents affected by this but not
yet re-saved will now load correctly.
* Saving a document, writing a new PARC file or saving the configuration no longer destroys the existing file if an error
occurs during the save: the new file is written separately and only replaces the old one once it
is complete. Appending to a PARC file is still done in place, so an error part way through an
append can leave partial data in the file.
* If saving a document fails, a dialog now says so. Previously the error only appeared in the
log, so it was easy to miss and think the document had been saved.
* Fixed a bug where *multidot* regions with a dot radius of 0 (single-pixel regions) were silently
deleted when a document was loaded, so they seemed not to have been saved. They were saved
correctly, so documents affected by this will now load with all their regions.
* Trackpad zooming works properly in the graph, image canvas and timeline views. Previously, scrolling
on a trackpad (particularly on a Mac) zoomed far too fast and could zoom the graph out of sight.
Scroll zooming is now smooth, the graph can't be zoomed out of sight, and you can pinch to zoom.
Pinch zooming may not work on Linux, depending on the windowing system - older X servers
don't support it.
* The *File/Show Filter and Reflectance Data* dialog now has a table of the selected camera's filters,
giving each filter's position, centre wavelength, FWHM and transmission, and noting whether its
response is simulated or clipped.
* Copying and pasting nodes now uses Qt's own clipboard, and PCOT no longer depends on the
`pyperclip` package. On Linux you no longer need to install `xclip`, `xsel` or `wl-clipboard`
for copy and paste to work. Linux clipboards vary a lot between distributions and desktops, so
please report any problems with copying and pasting nodes.
* Splitter bars (such as the one between the image and the spectrum view in the canvas, when the spectrum is shown) now have a solid
grip in the middle, to make it clearer that they can be dragged.
* The *sink* node's tab has a new *Save...* button, which saves the data it shows to a file: as a
PARC file for images, numbers, ROIs and spectra, or as a CSV file for tables and spectra (the same CSV
that `pcotbatch` writes). Non-image data is saved to a new default location, `saveddata` in the configuration. ROIs
saved in PARC files can now be loaded again - previously this failed.
* Fixed three bugs with PARC files: saving an image as PARC from the image canvas always failed,
undo or redo in a document with a PARC input failed with an error, and reading some PARC files
holding several images, such as camera data files with flats, caused a fatal error.
* The PARC input shows the selected item's description and a status area, and only items which can
be loaded can be selected. It now loads its data even if nothing in the graph reads the input.
* The main window's title now shows the document's filename, or "New" if it hasn't been saved.
* For Python scripts: changing the `params` of an ROI, *colourmap*, *manual register* or *stitch*
node and then running the document has no effect unless `doc.graph.nodeDataFromParams()` is called
first, because these nodes keep their real data elsewhere. The help for each of these nodes now has
a *Scripting* section saying which data to edit directly instead, which is usually easier.
* ENVI input now handles many more kinds of file. Previously only 32-bit float BSQ data was supported:
now BSQ, BIL and BIP interleaves, all the integer and float data types (except complex), both byte
orders, header offsets, and files with no wavelengths are loaded. Pixels matching the header's
`data ignore value` are marked as NODATA. ENVI files written by PCOT no longer have an ignore value
of 241, but files written by earlier versions do, so any pixel which is exactly 241 in those files
will be NODATA.
* ENVI headers' `data gain values` and `data offset values` can be applied to the data
(as `gain × value + offset`) with a new checkbox in the ENVI input, or with
`envi.apply_gains_and_offsets` in a `pcotbatch` parameter file, or the `apply_gains_and_offsets`
argument to `Document.setInputENVI()` in Python scripts. This is off by default, because
many files have already had them applied. They are stored as `gain` and `offset` ancillary data either
way, and the new `ancillary()` function gets any numeric ancillary data from an image, such as
`ancillary("gain", a)`.
* For Python scripts: `Document.setInputRGB()` now takes `debayer_algo`, `debayer_pattern`, `camera`
and `neg_method` arguments, so an RGB input can be debayered without setting the input method's
fields directly. Invalid values raise a `ValueError` (Issue #105).
* For Python scripts: `Document.getNodeByName()` now raises a `NameError` if more than one node has
the given name. Previously it silently returned the first one, which might not be the node you meant.
* In `pcotbatch` parameter files, an RGB input's Bayer pattern (`rgb.debayer_pattern`) and a multifile
input's camera (`multifile.camera`) are now left unchanged if not given. Previously, setting an RGB
input's filename also reset its Bayer pattern to the default in the configuration, overriding the
pattern saved in the document; and a multifile camera which happened to be the configuration's default
camera was ignored, so it couldn't override a preset.
* `pcotbatch` parameter files can change configuration settings, using the section names from the
configuration file: for example `configuration.sigfigs = 3`, or `tabular-provider.orientation = wv_rows`
for the layout of spectra CSV files. The changes only last for the run and are never saved. Because
of this, a document with a node called `inputs`, `outputs`, `configuration` or `tabular-provider` can
no longer be run in batch mode until the node is renamed.
* The *spectrum* node now outputs a new `spectra` type instead of a table. Spectra keep each
value's uncertainty and DQ, and can be saved in PARC files. **This changes the output of existing
documents:** rows are now sorted by ROI name (with numbers in numerical order, so "2" comes before
"10"), and columns by ascending wavelength. Previously they followed the order of the inputs and
bands. Graphs which connect the spectrum node to something expecting a table may need changing.
The spectrum node's inputs can now be spectra as well as images, so the output of one spectrum node
can be plotted together with images or other spectra in another.
* Spectra can be indexed in expressions by ROI name and wavelength: `a[0,440]` gives the value at
440nm for ROI "0", with its uncertainty and DQ. The old table-style indexing, such as
`a[0,m440,s440]`, still works. Unknown ROIs, wavelengths and columns are now errors, rather than
giving "NA" and failing later.
* Tables and spectra are shown as tables (in rows and columns) in the sink node and other views of
data, rather than as CSV text.
* Spectra now generate m (mean), sd (standard dev.) and n (sample count) columns. Previously the
sample count was called "pixel count," but Enfys (and other possible spectral sources) will change that.
* The layout of spectra tables can be changed with the new *Table settings...* button above the table:
values can be shown as separate mean, SD and sample count columns, mean and sample count only, or
mean±SD and sample count, and wavelengths can be columns (one row per spectrum, as before) or rows
(one row per wavelength). The sample count columns can also be hidden. The settings are saved in the configuration and apply to all spectra,
**including CSV files** saved from the sink node or written by `pcotbatch`.
* Numbers in tables are now given to the number of significant figures set in the configuration
(`sigfigs`), as they are elsewhere in PCOT. Previously they were rounded to five decimal places, so
very small values were written as 0. Large values keep all the digits before the decimal point.
* The *spectrum* node's plot can show wavelengths in nm or microns, and its y-axis label can be
changed (it is "reflectance" by default). The wavelength annotations no longer include "nm", because
the unit is now on the x-axis label. The *View as table* button shows the spectra as a table, which can
be saved as a CSV or PARC file. Axis labels in plots are no longer clipped at the edges of the plot.
* For plugin authors: plugins can now store their own settings in PCOT's configuration file, by
registering a section handler with `pcot.config.addConfigSection()`. Settings belonging to a plugin
which isn't loaded are kept when the configuration is saved. See
[The configuration system](devguide/config.md).
* The *reflectance* node has a new *calib* output giving its calibration data (the fit for each
filter and the points it was made from), which can be saved as a PARC file. Its input can also be
calibration data instead of an image, such as data loaded from a PARC file: the fits are then redone
using the node's fudge settings, and the target and angle controls are disabled.
* The *calibrate* node now takes calibration data (from a *reflectance* node or loaded from a file)
instead of separate *m* and *c* inputs, and matches each band of the image to the calibration by
filter. **Documents using the old calibrate node need to be rewired:** connect the reflectance
node's *calib* output to the calibrate node's *calib* input. There is also a `calibrate(img, calib)`
function, so scripts can calibrate many images with the same calibration data.
* Fixed a bug where undoing a change to an input (such as choosing a different file or PARC item) restored
the old settings but kept the new data, so the graph - and the document, if saved - had the wrong data
for the input. Undo now restores the input's data too, without reading any files, so it works even if
the original files are missing. **Undo now keeps old input data in memory:** after changing an input's
data, up to 16 earlier versions (8 undo and 8 redo steps) may be kept until they drop off the undo
history, which can use a lot of memory with large images.
* All changes to inputs can now be undone - previously only choosing an ENVI or RGB file or a PARC item
could be. This includes PDS4 inputs (reading, the multiplier, rescanning and product selection), RGB
debayering and camera settings, the ENVI gains and offsets option, multifile settings, and switching
between input methods. An open input window now updates after any undo or redo.
* PCOT now runs on Python 3.12 as well as 3.11, and no longer insists on an exact version of
OpenCV - any OpenCV from 4.10 can be used. PySide6 has moved from 6.9.3 to 6.12, and any 6.12.x
release can be used. PCOT can now also be
installed from PyPI with `pip install pcot` - see the installation instructions.
* PCOT now uses NumPy 2, along with newer versions of scikit-image (0.26) and of the `proctools`
and `passthrough` packages used to read PDS4 data. Repository installs need `poetry install` to
get these new versions - see the upgrading notes above. Results should be unchanged. Plugins which
use NumPy directly may need changes for NumPy 2 - see the
[NumPy 2 migration guide](https://numpy.org/devdocs/numpy_2_0_migration_guide.html).
* In Jupyter notebooks, images now display themselves: if an image (or a `Datum` holding one) is the
value of a cell, it is shown with its ROIs and annotations. Sets of spectra display as a spectrum plot,
and the new `pcot.plotting.spectrum` function draws spectrum plots with any of the spectrum node's
settings, in notebooks or scripts. Similarly, `pcot.plotting.histogram` plots histograms of an image's
bands, and calibration data from the reflectance node displays as the node's plot, which
`pcot.plotting.reflectance` draws with other settings. See
[Using PCOT in Jupyter notebooks](userguide/jupyter.md).
* The histogram node's bins now span only the pixels it counts. Previously BAD pixels, and pixels inside
the bounding box of a non-rectangular ROI but outside the ROI itself, could stretch the range (or, if they
held NaN, stop the node working), though they were never counted. Histograms of such images will have
different bins from before.
* The histogram node now outputs *histogram* data rather than a table, in the same way that the spectrum
node outputs spectra. It shows as a table with a row for each bin, giving its lower and upper edges, and
a column of counts for each band, headed with the band's wavelength (or its sources, for bands without
a single filter) - the other way round from before, so **CSV files saved from it will be laid out
differently**. In notebooks and scripts it displays as the node's plot, and gives the counts and
bin edges as numpy arrays.
* When PCOT is used as a library, it no longer changes the program's logging setup, and by default
shows only its warnings and errors rather than its informational messages. Scripts which relied on
seeing those messages can turn them back on - see "Logging" in the [library guide](devguide/library.md).
The `pcot` and `pcotbatch` commands are unaffected.
* You can now add your own spectral parameters for the *spectral parameter* node. Write a YAML file
of parameter groups and add it to "locations of user spectral parameters" in the settings. The groups
are loaded when PCOT next starts and appear in the node alongside the built-in ones. A group can't have
the same name as a built-in group or a group in another of your files. If a file is missing or has an
error in it, none of its groups are loaded and PCOT tells you why when it starts. Documents store only
the names of the group and parameter, so anyone you send a document to will need your file too. See
[Spectral parameter files](userguide/specparams.md) for the file format.

Site

* [Google maps](https://www.google.com/maps/place/50%C2%B011'47.1%22N+5%C2%B024'46.5%22W/@50.1961715,-5.412831,179m)
* [NLS Map (prior location)](https://maps.nls.uk/geo/explore/#zoom=17.0&lat=50.19530&lon=-5.41662&layers=6&b=ESRIWorld&o=100&marker=50.19537,-5.41682)
* A medieval cross, recently moved into the graveyard of St. Phillack's church. It marked the path to Lelant ferry and church, and may have been a glebe boundary marker.


## 1.0.0 2026-09-16 LITTLE DENNIS

The big one: PCOT has been migrated from PySide2 (Qt5) to PySide6 (Qt6), which is why this is
the first major version bump. Most of the migration is invisible to users - it's the same UI -
but there's a long tail of small Qt6-shaped fixes alongside it, and a couple of unrelated fixes
that were sitting on `dev` at the same time.

### Important: Python/Pyside version change

**This major version change (PySide2 to PySide6) also requires a more recent Python version (3.11),
so you will need to rebuild any existing Conda environment completely.**

Follow these instructions while inside the PCOT directory:

* `git pull` to pull the latest version (if you haven't done so already)
* `conda deactivate` to deactivate any existing environment
* `conda env remove -n pcot` to delete the old environment
* `conda create -n pcot python=3.11 poetry` to create a new environment with Poetry and the right Python version
* `conda activate pcot` to switch to the new environment
* `poetry install` to install PCOT

Aside from pulling the update and deleting the old environment, this is very similar to the install process given
in the [README on the main site](https://github.com/AU-ExoMars/PCOT).

You may find you get a lot of errors when you run `poetry install`. What they look like very much depends
on your system. This can be caused by Python picking up bits of your system's Python installation instead of your
Anaconda "sandbox." To fix this, make sure conda doesn't look at your system install at all:
```
conda env config vars set PYTHONNOUSERSITE=1 -n pcot
conda deactivate
conda activate pcot
```
and try running `poetry install` again.

Changes

* **Migrated to PySide6/Qt6** throughout the application (was PySide2/Qt5).
* Dark mode support (follows the OS theme).
* Windows now uses the Fusion style rather than the OS-native one, for consistency.
* Workaround for a GNOME/Wayland dialog decoration bug, and a config-editor checkbox crash, both
found during the migration.
* Canvas cursor hotspot and mouse-to-image mapping precision fixed at HiDPI scale factors.
* Canvas mouse-wheel zoom now actually zooms to the cursor position rather than drifting towards
the centre of the view, and middle-button panning now tracks the cursor properly instead of
moving at half speed.
* Fixes to circle ROI shift/ctrl-drag behaviour, the palette collapse/expand-all button, PDF
export, and a DQDelegate crash - all regressions found during the Qt6 migration.
* Multifile loader: left-justified bit-depth handling, and preset handling consolidated into a
single implementation (fixes a bug where presets could be double-applied).
* RGB and Multifile inputs now show the raw DN (digital number) range found in each loaded file,
before scaling; the Multifile file list is now a resizable/reorderable table.
* New `pix()` datumfunc to get a pixel value directly.
* Fixed `Value.out` to correctly use `config.data.sigfigs` (was a mutable default argument bug).
* Fixed a crash on undo/redo in documents containing macros.
* *crop* node no longer leaves a redundant full-image rectangular ROI behind after cropping.
* PDS4 directory scan now skips invalid files instead of aborting the whole scan.
* Pan/zoom with keyboard in canvas
* `clamp()` datumfunc now takes optional min/max arguments (was fixed to 0-1).
* Canvas right-click menu can store and load a view's centre/zoom, to sync the view between canvases.
* `expr` node: subtracting an ROI from an image (`A - B`) now "cuts a hole", producing an image whose
ROI is everything *outside* the given ROI (e.g. to exclude a calibration target from an operation).
* `expr` node: `a$N` now selects band index `N` directly when `N` is under 20, rather than always
being interpreted as a wavelength; the old `a$_N` index syntax is kept for compatibility.
* New `.all` property on images, giving an ROI covering the entire image.
* Input methods (Multifile, RGB, ENVI, PDS4, PARC) no longer read files or pop up warning dialogs
for inactive/unvisited tabs; missing source files/directories are now shown as a quiet in-tab
marker and banner instead, cached data is preserved rather than silently discarded, and a "Retry
missing inputs" button lets you re-check without reopening the document.
* RGB/ENVI input file tree panel is now resizable via a splitter.
* New global `--ignore-version` command line option to bypass PCOT file version checks.
* New `eval()` datumfunc for evaluating an expression string against an image passed in as `a`.
* *reflectance* node: fit table and plots now show each filter's CWL; dubious fits (negative or
very small gradient, line far from the origin) are flagged in a new warnings table; the controls
panel can be hidden/shown to give the plot more room; icons are now dark-mode-aware; per-patch plot
annotations now show the sample count used for each point.
* New (early/experimental) *spectral parameter* node: applies a named, pre-defined expression
(e.g. a band ratio or index) from a spectral parameter group to an image, selected via group/parameter
dropdowns. Ships with builtin AUPE LWAC, AUPE RWAC and PanCam parameter groups.
* `mean()`/`sum()`/`sd()`/`min()`/`max()` on a band with no unmasked pixels (e.g. entirely excluded
by ROI or bad-pixel DQ) now correctly return NODATA rather than leaking a numpy masked constant;
these functions also now correctly propagate DQ bits from their input into their result.
* Canvas RGB channel selectors now have a link button to lock the three channel combos together,
so changing one changes all three.
* Calibration target locator nodes *pct* and *colorchecker* have been improved, giving the user the option
of using the actual patch shape (Shape mode) (which can be scaled) or a flood fill from the centre (the previous
mode of operation) with a variable fill tolerance. The rectangular patches of the ColorChecker are now fully supported.
* Calibration target locator nodes have new "White Fill" and "Red Fill" ROI draw modes; single-band reflectance
plots now always show the fit title. 
* Macros that shadow a built-in node type's name are now ignored with a
warning, rather than silently causing confusing behaviour.
* *reflectance* node's filter-to-plot combo now shows each filter's wavelength, e.g. "C01L (640nm)".
* *spectrum* node: new wavelength annotation modes (none/line/line+FWHM) draw a marker line and rotated
wavelength label at each plotted point, with an optional pale band showing the filter's FWHM; the node's
controls panel has been reorganised into tabs (Plot/Layout/Display) to reduce clutter.
* Plot widgets (histogram, reflectance, spectrum) now have a right-click copy/save context menu; the
redundant Save buttons have been removed from those tabs.
* Canvas can now copy the current view to the clipboard, including ROIs, annotations and DQ overlays.
* Multifile/camera filter position matching is now more forgiving: positions like "L01" and "L1" (with or
without leading zeroes) are now treated as equivalent.
* `gencam`: flat field data can now be marked `leftjustified` (bits shifted to fill the container) when
building camera archives; simulated filter responses now support a super-Gaussian order parameter for more
realistic filter shapes.
* Input loading now falls back to the last good input data if a reload fails on save, and no longer resets
the canvas RGB mapping on save/reload.
* Canvas now has save/load view buttons next to the reset-view button, for quick access to the
store/load view location feature previously only available from the right-click menu.
* `expr` node's expression parser has been rewritten as a Pratt parser (was shunting-yard) - no
change to expression syntax, but should be easier to extend.
* Command-line subcommands (`gencam`, `genrefl`, `lscams`, `lsrefls`, `config`, etc.) now use
Click instead of a homebrew argparse dispatcher; `-h` works as a short form of `--help` again.
* `getflats`: bands with no flatfield data in the camera file are now substituted with a unity
flatfield instead of raising an error, so images can still be processed with partial calibration data.
* Canvas's missing-filter-data warning now lists the actual source files responsible, rather than
just showing a bare warning label.
* Batch parameter files: new Jinja2 `loadlist()` function to load a list of strings (comments,
blank lines and surrounding whitespace stripped) from a file for use in templates; documentation
of the Jinja2 templating system has been expanded, including a
[more complex example](userguide/batch/complex.md).
* New (early/placeholder) *colourcorrect* node and `colourcorrect()` datum function, performing
non-linearity correction, white balance and chromatic adaptation to convert a camera's native RGB
to sRGB. Currently supports AUPE (daylight) and HRC (tungsten) cameras/illuminants, selected via
separate camera+scene and illuminant parameters; more cameras and illuminants will follow.

Site

* [Google maps](https://maps.app.goo.gl/shgZTDwdUYhsvo3s9)
* [NLS Map](https://maps.nls.uk/geo/explore/#zoom=17.0&lat=50.09010&lon=-5.09618&layers=168&b=osm&o=100&marker=50.089616,-5.094837)
* A promontory fort (cliff castle), probably Iron Age, on a headland at St Anthony-in-Meneage
on the Lizard - the earthworks cutting off the headland show up well on LIDAR, though on the
ground it's mostly reduced to crop marks and a bank on the sloping southern side.



## Beta releases


## 0.13.0-beta 2026-07-03 KENWYN FOUR BURROWS

Quite a lot in this one. We don't have HRC colour correction yet, but it's
being worked on - it's a difficult problem (more accurately, getting it
into PCOT without pulling in a library that's 20 times bigger than PCOT itself
is difficult).

* [Favourites and macros](userguide/favesandmacros/index.md) - save nodes with
particular settings and also collections of nodes which work like a single node.
Both favourites and macros can be saved to archives which can be loaded on startup.
* PCOT now also has Malvar-He-Cutler and Menon (DDFAPD) demosaicing algorithms.
* Demosaicing now uses the "classical" Bayer pattern names (e.g. RGGB) and
not the rather weird OpenCV names.
* *PCA* node does both principal component analysis and decorrelation
stretches, and does so on all bands (not just the RGB representation).
* ***decorrstretch* node deprecated** - use *PCA* instead
* Search box for palette!
* [Settings dialog](userguide/settings.md) should make life easier for changing settings quickly.
* Unconnected *expr* inputs give a null datum rather than raising an
exception.
* *reflectance* node supports angle data (filter angle and $\phi$, $\theta$ for target).
* Raw loader crops overlong data and warns.
* [GUPPY](devguide/guppy.md), the Guide to Uncertainty in PCOT Python - how to write code that
propagates uncertainty.
* `TabData` is now `TabGeneric`, and if you use TaggedAggregate parameters
in your node it will incorporate an editor for those parameters.

* Refactoring of the `func_wrapper` and `stats_wrapper` mechanisms for
processing uncertainty.
* `genimg` datumfunc to quickly create images.
* Fixes to the *gen* node to make the pattern mode actually visible in the table columns.
* Better checking on "headless" setups (i.e. working on a server with no windowing system).
* New `config` subcommand for viewing/editing configuration from the command line.
* Better infinity/NaN handling when raising values to fractional powers (i.e. complex results).
* A lot of work on the system underlying the settings dialog: the
`AggregateEditorDialog`; this can also be used for node and macro params.
* Comparison operators `<` and `>`, and `ifelse` and `isnone` datumfuncs.
* Icon on canvas reset button.
* Log window can clear all text.


Site

* [Google maps](https://maps.app.goo.gl/xAyB7ho1L7fWrxbM8)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.6&lat=50.29125&lon=-5.14329&layers=168&b=osm&o=100&marker=50.291376,-5.143622)
* Barrow Cemetery in Cornwall, which straddles the old A30 just west of Chybucca.
Three of the barrows lie to the south, and one to the north.



## 0.12.0-beta 2026-03-04 JOANEY HOW

I've had to go quite a long way north to get a name I liked; this one's in
Somerset. There is a minor backward compatibility issue (camera data) but I'll
still make it a minor bump; most things will still work.

* Separation of camera and reflectance data
* *reflectance* node now calculates known reflectance from filter reponses
and patch reflectances
* measured filter and reflectance spectra supported (rather than simulated)
* transmission angles and patch incident stereo angles supported
* canvas spectrum widget has a variable area
* DATA type (e.g. from *spectrum* node) is now TABLE
* Better indexing operator for bands in *expr* allows e.g. `a[640,540]` or `a[R,G]`
* *decorr stretch* much improved: outputs eigenvals and SDs, permits variable
stretch, variable clipping of outliers (i.e. contrast stretch)
* archives hold metadata: type, author, date and a history if files are overwritten
* gamma correction on canvas
* multifile cache handling improvements
* many bug fixes

Site

* [Google maps](https://maps.app.goo.gl/qAyRYBYGGsFH9MbQ8)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.9&lat=51.17402&lon=-3.56298&layers=173&b=osm&o=100&marker=51.173872,-3.563206)
* One of three cairns on Dunkery Hill, near Minehead.


## Alpha releases

## 0.11.0-alpha 2025-10-24 IGNIOC STONE

Fenton, where are you?

* Some UI changes and fixes
* Various internal fixes to do with object deepcopy
* Basic debayering in the RGB input method (just bilinear, edge-aware and variable number of gradients)
* Separate plots in reflectance node to help check the line-fitting visually
* Graph updates to show progress as it runs
* Ctrl-click on a node to force recalculation
* *gradient* node is now *colourmap*

Site

* [Google maps](https://maps.app.goo.gl/LP64ezJdR6zuanhf9)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=19.5&lat=50.25550&lon=-5.01631&layers=173&b=ESRIWorld&o=100&marker=50.255610,-5.016593)
* An ancient stone cross, on which is written VITALI FILI TORRICI, in the village
of St. Clement, near Truro.


## 0.10.0-alpha 2025-06-12 HALWYN ROUND

I still miss Fenton Saurus. 

* New system for storing camera data in PARC files
* Subcommand system with special commands (lscams, gencam etc.)
* Reflectance correction (given data from the camera and a calib target)
* Various objects no longer require Documents for deserialisation
* Colorchecker (i.e. Macbeth) calibration target locator
* Some new nodes and functions (roicull, getflags, reflectance..)
* Small changes to canvas DQ viewing
* Staying at Python 3.9 for now

Site

* [Google maps](https://maps.app.goo.gl/McFRBkRP1fJBJhVw5)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.2&lat=50.08069&lon=-5.55111&layers=173&b=LIDAR_DTM_1m&o=100&marker=50.080691,-5.551571)
* Again, not much to see today, but the site of an ancient village near
Mousehole (pronounced "Mowzel" as I'm sure you're aware), which was
[revealed by cropmarks by the drought of 1976](https://www.megalithic.co.uk/article.php?sid=48151).


## 0.9.0-alpha 2025-02-17 GODOLPHIN HILL

I'll miss Fenton Saurus, that was a great name.

* New system for node parameters - the TaggedAggregate system. All nodes
updated to this where it makes sense.
* Batch runner (`pcotbatch`) first draft, which allows a graph to be run
from the command line with inputs and nodes able to be modified with a
text file, and outputs able to be captured and saved.
* Complete rewrite of `manual register` node
* "PARC" input and output file format - allows multispectral images with
uncertainty to be stored (and other data types too)
* Various bits of refactoring
* Issue fixes
* Yet more tests
* Nodes are now created by left-click dragging from the palette
* Nodes which have been renamed from their defaults have their name text
shown in bold
* Forced to downgrade minimum Python version to 3.9 temporarily

Site

* [Google maps](https://maps.app.goo.gl/cTNRrdoFFKnP3fzz8)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=16.6&lat=50.13351&lon=-5.37000&layers=168&b=osm&o=100&marker=50.132610,-5.370510)
* A stone age village, or rather the stones thereof, between
Penzance and Helston. Oddly no reference
to it on OS maps, [but it is real](https://www.megalithic.co.uk/article.php?sid=26603).

### 0.8.0-alpha 2024-07-25 FENTON SAURUS

Yes, really: [Fenton Saurus](https://www.megalithic.co.uk/article.php?sid=8106)

* More unit tests
* colour connector "swatch" generator script
* started work on dark/flat field generator
* Datum archives - a file format (.PARC) for saving Datum objects, with an associated
input method and exporters. Required because we have no other way of saving images
with uncertainty and DQ.
* DatumStore class wraps Archive objects so we can store Datum (this is used for the datum archives)
* *expr* uses a DataWidget, as does TabData.
* 1D vectors supported as a Datum.NUMBER type. Modifications made to datumfuncs
and operators permit this. Notably, the semantics of `mean`, `sd`, `sum`, `min` and
* square bracket parsing in expressions generates vector-creation and vector-index instructions
`max` have changed to operate band-wise and generate a vector when performed on images.
* Multiband extraction, e.g. `a$[640,550,440]`.
* `.bands` property generates a vector of wavelengths, so we can do `a$b.bands`, to get
the bands in `a` that are also in `b`, in the same order as in `b`.
* `.u` property
* properties graph tests and QoL work for test building
* precedence adjustments in expressions
* getSelection in document can help get selected nodes in plugins
* serialiseFields does a deepcopy - fixes undo bugs
* fixes to *roiexpr*; it no longer keeps UI data in the node so undo works better
* Cookbook in progress, but not part of the main repository to allow it to be updated more frequently
* First release for Zenodo

Site

* [Google maps](https://maps.app.goo.gl/gZNyVnhtnWJZD7gP6)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=19.0&lat=50.18107&lon=-5.44429&layers=173&b=osm&o=100&marker=50.181070,-5.444292)
* I can find very few references to this holy well in Lelant (near Hayle),
no accurate maps - and that's a shame because
it's an absolutely top-notch name.
Honestly, I'm [not making this one up](https://palden.co.uk/shiningland/files/Shining-Land-AppendixOne-SitesList.pdf). *Fenton* is probably
cognate with Welsh *ffynnon* (and English *fountain* for that matter).


### 0.7.0-alpha 2024-05-03 EAST PENTIRE

* Very many more unit tests
* Bug fixes
* Complete rewrite of spectrum system, using the SpectrumSet object
* Multidot now does painted regions and floodfill
* Joseph's PCT detector outputs image with ROIs
* Dump removed and sink enhanced
* TabData shows sources
* Inputs decoupled from Sources - Sources now use composition, not inheritance
* Comment box for nodes removed (it was never used)
* Direct multifile loading
* Direct PDS4 loading - required refactoring of entire PDS4 layer
* Direct ENVI loading
* Raw file loading from mono images supporting lots of formats
* Loader presets for multifile
* Operator overloading on Datum objects 
* The "datumfunc" system replacing hand-registration of functions
* flip and rotate functions (datumfuncs)
* String datum objects and strings usable in expr
* Docs on library usage
* Changes to nodes so that slow nodes can be disabled and very slow nodes start disabled. This
functionality existed before, but was "ad-hoc"
* Document.changed() is now Document.run() and forces disabled nodes to run
* Most nodes now store data in their outputs rather than a "node.out" which is then written to
an output
* Changes to multidot - doc improvements, UX and bug fixes

Site

* [Google maps](https://maps.app.goo.gl/z26XqeFk2d2qxQBA7)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=19.0&lat=50.41242&lon=-5.12464&layers=173&b=osm&o=100&marker=50.412152,-5.124204)
* Not much left of this barrow near Newquay due to erosion.

### 0.6.1-alpha 2023-10-04 DYNAS COVE (minor release)

* Multifile input can accept BMP files
* Better multifile documentation
* Filter specifications are no longer hardwired and are loaded from CSVs
* PANCAM and AUPE filters are default filter sets loaded in
* Others can be specified in a config file (and can override PANCAM and AUPE)
* Filter set no longer required by PDS4 input

Site

* [Google maps](https://maps.app.goo.gl/Gi4JDQDmLVubr2Cu7)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.9&lat=50.00484&lon=-5.10670&layers=173&b=osm&o=100&marker=50.004943,-5.106693)
* [Historic England says it's dubious](https://www.heritagegateway.org.uk/Gateway/Results_Single.aspx?uid=426425&sort=2&type=promontory%20fort&rational=a&class1=None&period=None&county=None&district=None&parish=None&place=&recordsperpage=10&source=text&rtype=&rnumber=&p=5&move=n&nor=240&recfc=0&resourceID=19191#aRt), given everyone's just *assuming*
there's a fort there because of the name (Cornish *dynas* is cognate with Welsh
*dinas* which now means "city" but also means "hillfort.") On the Lizard.


### 0.6.0-alpha 2023-09-11 DRIFT STONES

* uncertainty and error bit propagation in *expr* and all nodes 
* Testing quality and propagation rules (see [Principles](userguide/principles.md))
* Test graphs for nodes and other high-level functionality
* Test nodes for those graphs
* Tabular output on spectrum and histogram nodes
* Gen node for test patterns
* Refactoring of Datum
* Utility nodes - e.g. *roidq* for generating an ROI from DQ bits
* Output enhancements
    * Gradient node can export to PDF
    * Annotations (e.g. text labels) are now drawn on the painter at 
    high res, and have been refactored hugely
    * Annotations use thickness zero by default (the Qt "cosmetic" thickness)
* PCT detector node    
* ROI negation and refactoring of operators
* *roiexpr* node for composing ROIs using expressions
* Crude band depth node (needs work)
* A lot of bug fixes and regression fixes

Site

* [Google maps](https://maps.app.goo.gl/h3XQD2hbApq8NAng6)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.8&lat=50.09982&lon=-5.58473&layers=173&b=osm&o=100&marker=50.099463,-5.585171)
* A pair of nice standing stones near Penzance.


### 0.5.0-alpha 2023-03-08 CARLENNO ROUND

* Data quality and bit viewing on canvas
* Palette and canvas interface with collapsable sections
* Annotations (ROIs, legends) are now drawn onto the canvas rather than the image
* Export to PDF, SVG and PNG with those hi-res annotations
* *gradient* is much simpler, can overlay onto the image and can draw a legend

Site

* [Google maps](https://maps.app.goo.gl/E4dUxtzNa8YACXYd7)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.0&lat=50.22751&lon=-5.35716&layers=173&b=LIDAR_DTM_1m&o=64&marker=50.227777,-5.357533)
* An oval feature, site of a village, near Camborne.

### 0.4.0-alpha 2022-11-30 CAER BRAN

* Annotation system entirely rewritten
* PDF/PNG/SVG exporter
* Gradient legend annotation
* Doc updates

Site

* [Google maps](https://maps.app.goo.gl/R9WMNFJgoAnMmjg28)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=15.0&lat=50.10463&lon=-5.62712&layers=6&b=ESRIWorld&o=100&marker=50.104626,-5.627117)
* A small but perfectly formed circular hillfort west of Penzance.

### 0.3.0-alpha 2022-10-27 BEACON HUT

* Open source!
* PDS4 importer with proctools
* Ad-hoc Spectrum viewer in canvas
* Significant rewrite of expression execution code, permitting custom
types to have operations defined on them
* Direct input method for library use
* Improved default RGB mapping in canvas
* Testing
    * Basics testing
    * Testing of the operating principles (see [Principles](userguide/principles.md))
        * Source rules
        * ROI rules
* rect node can now be edited numerically
* circle node can add circular ROIs, which can be edited numerically.

Site

* [Google maps](https://maps.app.goo.gl/ZJc6vgXuQ66AAg8W6)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.8&lat=50.13336&lon=-5.22988&layers=6&b=ESRIWorld&o=100&marker=50.133545,-5.230464)
* A chambered cairn, or it could possibly be a hut, between Helston and
Falmouth.

### 0.2.0-alpha 2022-04-21 ANJARDEN SPRING


* "pixel scanning" on canvases, shows spectrum of pixel when active
* custom cursor, pixel under cursor highlighted at high zooms
* text toggle button (currently unused)
* fixes to example plugin
* added macos.spec for pyinstaller
* archive system shows progress when loading each archive element
* Issue 1 fix (multiple tab closes when main window reinitialised)
* dynamic type determination for expr output
* can connect incompatible node outputs to inputs; indicated as red arrows
* infinite recursion in ROI nodes fix
* splash screen for Windows/Linux pyinstaller startup (not yet supported
on MacOS pyinstaller)
* custom Datum and connection brush types now easy
* expr resizing regression fix
* multiple input buttons after load/resize fix
* status bar repaints on ui.msg, so it's updated in load and perform
* context menu on editable text caused a crash (bug in Qt). Workaround.
* comment boxes

Site

* [Google maps](https://maps.app.goo.gl/cWShaVzuMTzHM2nz6)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=19.0&lat=50.10180&lon=-5.61240&layers=173&b=ESRIWorld&o=100&marker=50.101840,-5.612444)
* A rather boggy sacred spring near Penzance.

### 0.1.0-alpha 2022-03-02 ALSIA WELL

* Initial alpha release outside Aberystwyth

Site

* [Google maps](https://maps.app.goo.gl/NarVjkFAhuqsHUL68)
* [NLS map](https://maps.nls.uk/geo/explore/#zoom=17.3&lat=50.06951&lon=-5.64255&layers=173&b=ESRIWorld&o=100&marker=50.069042,-5.644670)
* A holy well near Land's End, recently refurbed.
