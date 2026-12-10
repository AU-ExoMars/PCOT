"""RGB input tests"""
import pcot
from pcot.datum import Datum
from pcot.document import Document
from fixtures import *
from pcot.inputs.rgb import RGBInputMethod


def test_rgb_load(globaldatadir):
    """Test we can load an RGB file (a PNG)"""
    pcot.setup()
    doc = Document()
    # having created a document, set an input. Try one that doesn't exist first.
    assert doc.setInputRGB(0, "thisfiledoesntexist234234.png") == 'Cannot load image thisfiledoesntexist234234.png'
    assert doc.setInputRGB(0, "thisfiledoesntexist234234") == 'Cannot load image thisfiledoesntexist234234 - not a valid raster format'
    assert doc.setInputRGB(0, str(globaldatadir / "basn0g01.png")) is None  # now try the right one
    # create a document with just an input node in it, to bring that input into the document's graph
    node = doc.graph.create("input 0")
    # notify the document changed
    doc.run()
    # and get the output of the node, which should be the image loaded from the ENVI
    img = node.getOutput(0, Datum.IMG)
    # check the basic stats
    assert img.channels == 3
    assert img.w == 32
    assert img.h == 32
    assert np.array_equal(img.img[0][0], (1, 1, 1))
    assert np.array_equal(img.img[31][31], (0, 0, 0))

    assert len(img.sources) == 3
    for sourceSet, colname in zip(img.sources, ['R', 'G', 'B']):
        #  First, make sure each band has a source set of a single source
        assert len(sourceSet) == 1
        s = sourceSet.getOnlyItem()
        assert isinstance(s.band, str)      # not a filter, just a named band
        assert s.inputIdx == 0
        print(s.external)


def test_rgb_script_parameters(globaldatadir):
    """Test that setInputRGB passes its optional debayer/camera/negative parameters through to the
    input method (case-insensitively, stored in canonical form) and that they affect the loaded image."""
    pcot.setup()
    fname = str(globaldatadir / "basn2c16.png")

    # load without debayering first, for comparison
    doc = Document()
    assert doc.setInputRGB(0, fname) is None
    node = doc.graph.create("input 0")
    doc.run()
    plain = node.getOutput(0, Datum.IMG)

    doc = Document()
    assert doc.setInputRGB(0, fname, debayer_algo="mhc", debayer_pattern="grbg",
                           camera="none", neg_method="clip") is None
    method = doc.inputMgr.inputs[0].getActive()
    assert isinstance(method, RGBInputMethod)
    assert method.debayer_algo == "MHC"
    assert method.debayer_pattern == "GRBG"
    assert method.camera == "NONE"
    assert method.neg_method == "Clip"

    node = doc.graph.create("input 0")
    doc.run()
    img = node.getOutput(0, Datum.IMG)
    assert img.channels == 3
    assert img.w == plain.w and img.h == plain.h
    # debayering from the first band only should give a different image
    assert not np.array_equal(img.img, plain.img)


def test_rgb_script_parameters_invalid(globaldatadir):
    """Test that setInputRGB rejects invalid optional parameters with ValueError and leaves the
    input unchanged."""
    pcot.setup()
    doc = Document()
    fname = str(globaldatadir / "basn2c16.png")
    assert doc.setInputRGB(0, fname, debayer_algo="MHC") is None
    method = doc.inputMgr.inputs[0].getActive()

    for kwargs in ({'debayer_algo': 'NOTANALGO'},
                   {'debayer_pattern': 'RGBG'},
                   {'camera': 'NOTACAMERA234234'},
                   {'neg_method': 'Explode'}):
        with pytest.raises(ValueError):
            doc.setInputRGB(0, "otherfile.png", **kwargs)
        # nothing should have changed
        assert method.fname == fname
        assert method.debayer_algo == "MHC"
