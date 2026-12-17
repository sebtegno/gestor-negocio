from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel

from .. import marca
from ..version import VERSION
from .inicio_view import InicioView
from .stock_view import StockView
from .clientes_view import ClientesView
from .proveedores_view import ProveedoresView
from .balance_view import BalanceView
from .cotizaciones_view import CotizacionesView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{marca.NOMBRE_EMPRESA.title()} — Gestión de negocio  (v{VERSION})")
        self.resize(1050, 680)

        contenedor = QWidget()
        contenedor.setObjectName("contenido")
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._crear_cabecera())

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        self.inicio_view = InicioView()
        self.stock_view = StockView()
        self.clientes_view = ClientesView()
        self.proveedores_view = ProveedoresView()
        self.cotizaciones_view = CotizacionesView()
        self.balance_view = BalanceView()

        tabs.addTab(self.inicio_view, "INICIO")
        tabs.addTab(self.stock_view, "STOCK")
        tabs.addTab(self.clientes_view, "CLIENTES")
        tabs.addTab(self.proveedores_view, "PROVEEDORES")
        tabs.addTab(self.cotizaciones_view, "COTIZACIONES / FACTURAS")
        tabs.addTab(self.balance_view, "BALANCE")

        # Refrescar la pestaña al abrirla, por si cambió algo desde otra.
        tabs.currentChanged.connect(self._on_tab_changed)
        self._tabs = tabs
        layout.addWidget(tabs)

        self.setCentralWidget(contenedor)

        # Marca de autoría flotante, abajo a la derecha (siempre visible, sobre todo el contenido).
        self._marca_autor = QLabel("Desarrollado por Sebastián Leys · © 2026", contenedor)
        self._marca_autor.setObjectName("marcaAutor")
        self._marca_autor.setStyleSheet(
            "QLabel#marcaAutor { color: #6b7280; font-size: 11px; background: transparent; padding: 2px 8px; }")
        self._marca_autor.setAttribute(Qt.WA_TransparentForMouseEvents)
        self._contenedor = contenedor
        contenedor.installEventFilter(self)
        self._ubicar_marca()

    def _ubicar_marca(self):
        m = self._marca_autor
        m.adjustSize()
        c = self._contenedor
        m.move(max(0, c.width() - m.width() - 8), max(0, c.height() - m.height() - 6))
        m.raise_()

    def eventFilter(self, obj, event):
        if obj is getattr(self, "_contenedor", None) and event.type() == QEvent.Resize:
            self._ubicar_marca()
        return super().eventFilter(obj, event)

    def showEvent(self, event):
        super().showEvent(event)
        self._ubicar_marca()

    def _crear_cabecera(self) -> QWidget:
        cabecera = QWidget()
        cabecera.setObjectName("cabecera")
        caja = QVBoxLayout(cabecera)
        caja.setContentsMargins(24, 14, 24, 14)
        caja.setSpacing(2)

        titulo = QLabel(marca.NOMBRE_EMPRESA)
        titulo.setObjectName("tituloCabecera")
        subtitulo = QLabel(marca.SUBTITULO)
        subtitulo.setObjectName("subtituloCabecera")
        caja.addWidget(titulo)
        caja.addWidget(subtitulo)
        return cabecera

    def _on_tab_changed(self, index: int):
        widget = self._tabs.widget(index)
        if hasattr(widget, "refrescar"):
            widget.refrescar()
