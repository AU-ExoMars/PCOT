import logging
import time
from collections import deque
from pathlib import Path
from typing import Dict, List, Optional

import pcot.config
from pcot import inputs, ui
from pcot.documentsettings import DocumentSettings
from pcot.inputs.inp import InputManager
from pcot.macros import XFormMacro
from pcot.ui.mainwindow import MainUI
from pcot.utils import archive
from pcot.xform import XFormGraph, XForm, XFormType

logger = logging.getLogger(__name__)


class UndoRedoStore:
    """Handles storing data for undo/redo processing. There are two stacks involved - 'undo' and 'redo.'
    How it works is described under each method, but the usage is:
    To mark that a change is about to happen, call mark() to record the state before the change.
    To indicate the last 'mark' was a mistake (because an error occurred during the operation), call unmark.
    To undo a change, call undo to get the previous state.
    To redo a change, call redo to get the new state.
    Use canUndo and canRedo to check the above calls are valid to make."""

    def __init__(self):
        """Initialise the system"""
        self.undoStack = deque(maxlen=8)
        self.redoStack = deque(maxlen=8)

    def clear(self):
        """Clear the two stacks, so that neither undo or redo are possible."""
        self.undoStack.clear()
        self.redoStack.clear()

    def canUndo(self):
        """return true if undo is possible (if there is data on the undo stack)"""
        logger.debug(f"UNDO STACK LEN: {len(self.undoStack)}")
        return len(self.undoStack) > 0

    def canRedo(self):
        """return true if redo is possible (if there is data on the redo stack)"""
        logger.debug(f"REDO STACK LEN: {len(self.redoStack)}")
        return len(self.redoStack) > 0

    def mark(self, state):
        """Document is about to change - record an undo point. All redo points
        are removed; this is a real external change made by a user."""
        self.undoStack.append(state)
        self.redoStack.clear()

    def unmark(self):
        """The last undo point is a mistake; perhaps an exception occurred during the
        change. Abandon and do not move to redo stack"""
        self.undoStack.pop()

    def undo(self, state):
        """Perform an undo, returning the new state or None. This pushes the current state (which must be
        passed in) to the redo stack, pops a state from the undo stack, and returns it."""
        if self.canUndo():
            x = self.undoStack.pop()
            self.redoStack.append(state)
        else:
            x = None
        return x

    def redo(self, state):
        """Perform a redo, returning the new state or None. This pushes the current state (which must be
        passed in) to the undo stack ,pops a state from the redo stack, and returns it."""
        if self.canRedo():
            x = self.redoStack.pop()
            self.undoStack.append(state)
        else:
            x = None
        return x

    def status(self):
        """return the sizes of undo and redo stacks"""
        return len(self.undoStack), len(self.redoStack)


class Document:
    """This class contains the main graph, inputs and macros for a PCOT document"""

    graph: XFormGraph
    macros: Dict[str, XFormMacro]
    inputMgr: InputManager
    settings: DocumentSettings
    undoRedoStore: UndoRedoStore
    nodeInstances: Dict[XFormType, List[XForm]]

    def __del__(self):
        pass

    def __init__(self, fileName: Optional[Path] = None):
        """Create a new document, and (optionally) load a file into it"""
        self.graph = XFormGraph(self, False)  # false - is not a macro
        self.inputMgr = InputManager(self)
        self.macros = {}
        self.favourites = {}
        self.settings = DocumentSettings()
        self.undoRedoStore = UndoRedoStore()
        self.nodeInstances = {}
        self.fileName = None
        self.metadata = {'author': 'unsaved', 'history': []}

        if fileName is not None:
            self.load(fileName)
        else:
            self.graph.create("input 0")

    def serialise(self, internal=False, saveInputs=True):
        """create a dictionary of everything in the app we need to save: global settings,
        the graph, macros etc. If internal is true, this data is used for internal undo/redo
        stuff and should operate very quickly without loading data. As such, it may not actually
        perform a strict serialisation - you'll get information out with references in etc."""
        macros = {}
        for k, v in self.macros.items():
            macros[k] = v.graph.serialise()

        d = {'SETTINGS': self.settings.serialise(),
             'INFO': {'author': pcot.config.getUserName(),
                      'date': time.time()},
             'GRAPH': self.graph.serialise(),
             'INPUTS': self.inputMgr.serialise(internal, saveInputs=saveInputs),
             'MACROS': macros,
             'FAVOURITES': {f.name: f.serialise() for f in self.favourites.values()}
             }
        return d

    def deserialise(self, d, deserialiseInputs=True, internal=False, closetabs=True):
        """deserialise everything from the given top-level dictionary into an existing graph;
        also deserialises the macros (which are global to all graphs).
        Deserialising the inputs is optional : we don't do it if we are loading templates
        or if there is no INPUTS entry in the file, or there's no input manager (shouldn't
        happen unless we're doing something weird like loading a macro prototype graph)

        If internal is True, then we are deserialising for internal purposes, such as undo/redo.
        If closetabs is true, when we delete the existing nodes we also close any open tabs
        they may have. We don't do that when we are replacing the graph from a memento using
        replaceGraph (as in undo/redo). In that case, we keep the tabs open and patch the tabs
        to point to the new nodes.

        """
        # deserialise macros before graph! The incoming data is the complete macro set, so
        # clear out any existing macros first (they'll otherwise collide by name - this is
        # particularly an issue for undo/redo, which deserialises back into the same Document).
        if 'MACROS' in d:
            self.macros.clear()
            for k, v in d['MACROS'].items():
                if k in XFormType.all():
                    ui.warn(f"Macro '{k}' has the same name as a built-in node type and will be ignored.")
                    continue
                XFormMacro(self, k, data=v)  # will autoregister, so it ends up in self.macros and the palette!

        if 'FAVOURITES' in d:
            from pcot.xforms.favourite import Favourite
            self.favourites = {x['name']: Favourite(json=x) for x in d['FAVOURITES'].values()}

        # True to delete existing nodes first
        # and we also might not want to delete any tabs (for undo)
        self.graph.deserialise(d['GRAPH'], True, closetabs=closetabs)

        if 'INPUTS' in d and deserialiseInputs:
            self.inputMgr.deserialise(d['INPUTS'], internal)

        self.settings.deserialise(d['SETTINGS'])

    def saveToMemoryArchive(self):
        """Save the document to a memory archive, returning the compressed data."""
        logger.debug("saving doc to memory archive")
        with archive.MemoryArchive() as arc:
            arc.writeJson("JSON", self.serialise())
        logger.debug("save done")
        return arc.get()  # return the raw data

    def loadFromMemoryArchive(self, compressed_data):
        """Load the document from a memory archive. Does nothing special (e.g. adding to recent, setting
        filenames [except for a default] or showing status)"""
        with archive.MemoryArchive(compressed_data) as arc:
            d = arc.readJson("JSON")
        self.deserialise(d)
        self.fileName = f"(from memory archive)"

    def save(self, fname, saveInputs=True):
        # note that the archive mechanism deals with numpy array saving and also
        # saves to a temp file which only replaces the target if there's no exception.
        with archive.FileArchive(fname, 'w', type=archive.ArchiveType.DOCUMENT) as arc:
            arc.writeJson("JSON", self.serialise(saveInputs=saveInputs))
            pcot.config.addRecent(fname)
            self.metadata = arc.metadata    # keep a ref to the metadata from the archive
        self.fileName = fname   # only once the save has succeeded

    def load(self, fname: Path, add_to_recents=True):
        """Load data into this document - is used in ctor, can also be used on existing document.
        Also adds to the recent files list.
        May throw exceptions, typically FileNotFoundError"""
        with archive.FileArchive(fname, progressCallback=lambda s: ui.msg(s)) as arc:
            dd = arc.readJson("JSON")
            ver_ok = pcot.compatible_version_check(arc.metadata.pcotversion)
            if not ver_ok:
                raise ValueError(f"Cannot load document from {fname} - it is version {arc.metadata.pcotversion}, this PCOT can only load >{pcot.oldest_valid_version}")
            self.deserialise(dd)
            if add_to_recents:  # don't do this when we're loading macro/fave archives for import
                pcot.config.addRecent(fname)
            self.metadata = arc.metadata    # keep a ref to the metadata from the archive
            self.fileName = fname

    ## generates a new unique name for a macro.
    def getUniqueUntitledMacroName(self):
        ct = 0
        while True:
            name = 'untitled' + str(ct)
            if name not in self.macros:
                return name
            ct += 1

    def setCaption(self, i):
        self.settings.captionType = i

    def run(self, forceRunDisabled=True):
        """This forces the graph to run, including all nodes which have been disabled. It is typically called from
        scripts and tests. It is not necessary to call this from the UI, as the graph will run automatically.
        If the argument is False, then disabled nodes will not be run."""
        self.graph.changed(forceRunDisabled=forceRunDisabled)

    def setInputData(self, inputidx, inputType, fn):
        """helper for external code - set input to some input type and run code to set data."""
        i = self.inputMgr.inputs[inputidx]
        i.setActiveMethod(inputType)
        fn(i.getActive())  # run a function on active method
        # force an immediate read; it's OK, the data should be cached. This is done so we can return
        # a success/failure status/
        i.invalidate()
        i.get()
        return i.exception

    def setInputENVI(self, inputidx, fname, apply_gains_and_offsets: Optional[bool] = None):
        """set graph's input to an ENVI. If apply_gains_and_offsets is None the input's existing
        setting is kept (False for a new document)."""
        def f(method):
            method.setFileName(fname)
            if apply_gains_and_offsets is not None:
                method.apply_gains_and_offsets = apply_gains_and_offsets
        return self.setInputData(inputidx, inputs.Input.ENVI, f)

    def setInputPARC(self, inputidx, fname, itemname='main'):
        """set graph's input to a PARC"""
        return self.setInputData(inputidx, inputs.Input.PARC, lambda method: method.setFileAndItem(fname, itemname))

    def setInputRGB(self, inputidx, fname, debayer_algo=None,
                    debayer_pattern=None, camera=None, neg_method=None):
        """
        set graph's input to RGB. Any of the optional arguments left as None keep the input's
        existing setting (the defaults for a new document). String arguments are case-insensitive.
        - fname: the filename to load
        - debayer_algo: "NONE" or a debayering algorithm from DEBAYER_ALGOS (see pcot.utils.demosaicing).
          If the image is multiband, only the first band will be used.
        - debayer_pattern: the pattern of the pixels for debayering, from VALID_BAYER_PATTERNS
          (see pcot.utils.demosaicing).
        - camera: "NONE" or the name of a camera, which must have R, G and B filters.
        - neg_method: "Leave" to leave untouched, otherwise one of NEGATIVE_PROCESSING_METHODS
          (see pcot.utils.demosaicing)

        Raises ValueError if any of the optional arguments is invalid, in which case the input is
        not changed. Otherwise returns None on success or an error message if the load fails.
        """
        from pcot.utils.demosaicing import DEBAYER_ALGOS, VALID_BAYER_PATTERNS, NEGATIVE_PROCESSING_METHODS
        from pcot.cameras import getCameraNames

        def canonical(name, value, valid):
            # case-insensitive match against a list of valid values, returning the canonical form
            for v in valid:
                if v.upper() == value.upper():
                    return v
            raise ValueError(f"invalid {name} '{value}': must be one of {', '.join(valid)}")

        # validate everything before touching the input
        if debayer_algo is not None:
            debayer_algo = canonical("debayer_algo", debayer_algo, DEBAYER_ALGOS)
        if debayer_pattern is not None:
            debayer_pattern = canonical("debayer_pattern", debayer_pattern, VALID_BAYER_PATTERNS)
        if camera is not None:
            camera = canonical("camera", camera, ["NONE"] + getCameraNames())
        if neg_method is not None:
            neg_method = canonical("neg_method", neg_method, NEGATIVE_PROCESSING_METHODS)

        def fn(method):
            method.setFileName(fname)
            if debayer_algo is not None:
                method.debayer_algo = debayer_algo
            if debayer_pattern is not None:
                method.debayer_pattern = debayer_pattern
            if camera is not None:
                method.camera = camera
            if neg_method is not None:
                method.neg_method = neg_method

        return self.setInputData(inputidx, inputs.Input.RGB, fn)

    def setInputMulti(self, inputidx, directory, fnames, filterpat=None, camera=None, bitdepth=None,
                      leftjustified=False, rawloader=None):
        """set graph's input to multiple files"""
        camera = camera or pcot.config.data.default_camera

        def fn(method):
            method.setFileNames(directory, fnames, filterpat, camera, bitdepth, leftjustified)
            method.setRawLoader(rawloader)


        return self.setInputData(inputidx, inputs.Input.MULTIFILE, fn)

    def setInputPDS4(self, inputidx, products):
        """Set a PDS4 input to a set of proctools DataProducts. Must be able to combine them into a single datum
        (e.g. could be mono images of the same resolution)"""
        return self.setInputData(inputidx, inputs.Input.PDS4, lambda method: method.setProducts(products))

    def setInputDirect(self, inputidx, datum):
        """Set graph's input directly to a datum"""
        return self.setInputData(inputidx, inputs.Input.DIRECT, lambda method: method.setDatum(datum))

    def setInputDirectImage(self, inputidx, imageCube):
        """Set graph's input directly to an imagecube (used in scripting)"""
        return self.setInputData(inputidx, inputs.Input.DIRECT, lambda method: method.setImageCube(imageCube))

    def getNodeByName(self, name):
        """get a node by its DISPLAY name, not its internal UUID. Raises a NameError if not found."""
        # this is a little ugly, but it's plenty quick enough and avoids problems
        xs = [n for n in self.graph.nodes if n.displayName == name]
        if len(xs) == 0:
            raise NameError("Node {} not found".format(name))
        if len(xs) > 1:
            raise NameError("Node {} found multiple times".format(name))
        return xs[0]

    def mark(self):
        """We are about to perform a change, so mark an undo/redo point"""
        self.undoRedoStore.mark(self.serialise(internal=True))
        self.showUndoStatus()

    def unmark(self):
        """The last placed mark was actually a mistake (perhaps led to an exception)
        so just remove it, but do not transfer it to the redo stack"""
        self.undoRedoStore.unmark()
        self.showUndoStatus()

    def replaceDataForUndo(self, data):
        """Completely restore the document from a memento.
        In actuality only the graph changes and the document is actually the same, but
        the windows should all use the new graph."""

        # we don't delete any old tabs here.
        self.deserialise(data, internal=True, closetabs=False)
        for w in MainUI.getWindowsForDocument(self):
            w.replaceDocumentForUndo(self)  # and this must repatch the tabs we didn't delete
        # and update any open input windows to show the restored input settings and data
        for inp in self.inputMgr.inputs:
            if inp.window is not None:
                inp.window.onUndoRedo()
        self.showUndoStatus()

    def nodeAdded(self, node):
        """A node has been added, insert it into the instance list for the type"""
        if node.type not in self.nodeInstances:
            self.nodeInstances[node.type] = []
        self.nodeInstances[node.type].append(node)

    def nodeRemoved(self, node):
        """A node has been removed, remove it from the instance list for the type"""
        if node.type in self.nodeInstances:
            self.nodeInstances[node.type].remove(node)

    def getInstances(self, tp):
        if tp in self.nodeInstances:
            return self.nodeInstances[tp]
        else:
            return []

    def canUndo(self):
        return self.undoRedoStore.canUndo()

    def canRedo(self):
        return self.undoRedoStore.canRedo()

    def undo(self):
        if self.canUndo():
            data = self.undoRedoStore.undo(self.serialise(internal=True))
            self.replaceDataForUndo(data)
        self.showUndoStatus()

    def redo(self):
        if self.canRedo():
            data = self.undoRedoStore.redo(self.serialise(internal=True))
            self.replaceDataForUndo(data)
        self.showUndoStatus()

    def clearUndo(self):
        self.undoRedoStore.clear()
        self.showUndoStatus()

    def showUndoStatus(self):
        for w in MainUI.getWindowsForDocument(self):
            w.showUndoStatus()

    def clear(self):
        """Delete all nodes - do this if you intend to drop the document. Here's why:
        Macros require that all static type objects keep a list of their instances. That means that
        when a document variable is set to null, it doesn't get garbage collected because all those
        instances still contain refs to that doc's nodes."""
        self.graph.clearAllNodes(True)

    def getSelection(self):
        """Get the selected nodes in the graph - useful in user plugins."""
        if self.graph.scene is None:
            return []  # there's no scene, so no selection
        return self.graph.scene.selection

    def importFrom(self, doc, macs=None, favs=None):
        """Import macros and favourites from another document. If no lists are provided, all are imported."""
        if macs is None:
            macs = doc.macros.keys()
        if favs is None:
            favs = doc.favourites.keys()

        # in both cases, we serialise/deserialise to do the import, to make sure nothing else of the source
        # document gets copied over by mistake.
        for name in macs:
            if name in doc.macros:
                if name in self.macros:
                    ui.warn(f"Macro {name} already exists, skipping.")
                    continue
                if name in XFormType.all():
                    ui.warn(f"Macro '{name}' has the same name as a built-in node type and will be ignored.")
                    continue
                s = doc.macros[name].graph.serialise()
                p = XFormMacro(self, name)
                p.graph.deserialise(s, True)

        for name in favs:
            from pcot.xforms.favourite import Favourite
            if name in doc.favourites:
                if name in self.favourites:
                    ui.warn(f"Favourite {name} already exists, skipping.")
                    continue
                s = doc.favourites[name].serialise()
                f = Favourite(json=s)
                self.favourites[name] = f

        ui.mainwindow.MainUI.rebuildPalettes(doc=self)

    def importFromConfigArchives(self):
        """Import macros and favourites from all PCOT files listed in the config.
        NOT called from the ctor lest recursion; called from the New action in the UI and when
        creating the initial document on startup"""
        for x in pcot.config.getDefaultDir("macrosandfaves"):
            try:
                doc = Document()
                doc.load(x, add_to_recents=False)
                self.importFrom(doc)
            except Exception as e:
                ui.error(f"Error importing from PCOT macros/faves file: {x}: {e}")


