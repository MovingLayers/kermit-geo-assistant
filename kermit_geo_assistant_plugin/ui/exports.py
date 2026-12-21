"""Saving results from the chat: an Excel download of the server and the PDF of a print layout."""

import os
import re

from qgis.core import QgsBlockingNetworkRequest, QgsLayoutExporter, QgsLegendRenderer, QgsLegendStyle, QgsMapLayerLegendUtils, QgsMapLayerType, QgsProject
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtNetwork import QNetworkRequest
from qgis.PyQt.QtWidgets import QFileDialog

from ..texts import text as tr

FORBIDDEN_IN_FILE_NAME = re.compile(r'[\\/:*?"<>|]+')


def suggested_path(file_name):
    """The folder of the QGIS project, or the home folder, with the file name."""
    folder = QgsProject.instance().homePath() or os.path.expanduser("~")
    return os.path.join(folder, FORBIDDEN_IN_FILE_NAME.sub(" ", file_name).strip())


def open_file(path):
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))


def save_excel(parent, url, file_name):
    """Ask where to save, fetch the file from the server link and save it. Returns an error text, or "" when done or cancelled."""
    path, _ = QFileDialog.getSaveFileName(parent, tr("save_excel_title"), suggested_path(file_name), tr("excel_filter"))
    if not path:
        return ""
    request = QgsBlockingNetworkRequest()
    if request.get(QNetworkRequest(QUrl(url))) != QgsBlockingNetworkRequest.NoError:
        return tr("download_failed")
    try:
        with open(path, "wb") as target:
            target.write(bytes(request.reply().content()))
    except OSError:
        return tr("save_failed")
    open_file(path)
    return ""


def is_classified(layer):
    if layer.type() != QgsMapLayerType.VectorLayer or layer.renderer() is None:
        return False
    return layer.renderer().type() != "singleSymbol"


def style_title(node, layer, legend):
    """A classified layer gets a bold title, the title of any other layer stays plain."""
    if is_classified(layer):
        QgsLegendRenderer.setNodeLegendStyle(node, QgsLegendStyle.Group)
    elif layer.type() == QgsMapLayerType.RasterLayer:
        # only the name, no band entries
        QgsMapLayerLegendUtils.setLegendNodeOrder(node, [])
        legend.model().refreshLayerLegend(node)


def refresh_legend(layout):
    """List the layers that are switched on now, with every category of a classified layer."""
    legend = layout.itemById("legend")
    if legend is None:
        return
    project = QgsProject.instance()
    legend.setAutoUpdateModel(False)
    group = legend.model().rootGroup()
    group.clear()
    switched_on = [n.layer() for n in project.layerTreeRoot().findLayers() if n.isVisible() and n.layer() is not None]
    # the single-symbol layers first, then the classified layers, each in layer tree order
    others = [l for l in switched_on if not is_classified(l)] + [l for l in switched_on if is_classified(l)]
    for layer in others:
        style_title(group.addLayer(layer), layer, legend)
    legend.updateLegend()


def export_layout_pdf(parent, layout_name, file_name):
    """Ask where to save and export the print layout of the project as a PDF. Returns an error text, or "" when done or cancelled."""
    layout = QgsProject.instance().layoutManager().layoutByName(layout_name)
    if layout is None:
        return tr("layout_missing", name=layout_name)
    path, _ = QFileDialog.getSaveFileName(parent, tr("save_pdf_title"), suggested_path(file_name + ".pdf"), tr("pdf_filter"))
    if not path:
        return ""
    if not path.lower().endswith(".pdf"):
        path += ".pdf"
    refresh_legend(layout)
    result = QgsLayoutExporter(layout).exportToPdf(path, QgsLayoutExporter.PdfExportSettings())
    if result != QgsLayoutExporter.Success:
        return tr("export_failed")
    open_file(path)
    return ""
