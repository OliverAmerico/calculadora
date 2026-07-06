import sys, math, random
from dataclasses import dataclass
import numpy as np

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QLinearGradient
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QSpinBox, QDoubleSpinBox, QTableWidget,
    QTableWidgetItem, QStackedWidget, QMessageBox, QRadioButton, QButtonGroup
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

APP_TITLE = "Calculadora de Simulación - Oliver Calcinas"

# ========================= ESTILO GENERAL =========================
STYLE = """
QMainWindow, QWidget { background: #050b16; color: #f4f7ff; font-family: Segoe UI, Arial; }
QFrame#Card { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #10213a, stop:1 #060d1c); border: 1px solid #27496b; border-radius: 16px; }
QFrame#Panel { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0d1b31, stop:1 #071225); border: 1px solid #24405f; border-radius: 13px; }
QLabel#Title { font-size: 25px; font-weight: 900; color: #ffffff; }
QLabel#SubTitle { font-size: 14px; font-weight: 700; color: #cbd7ea; }
QLabel#Section { font-size: 14px; font-weight: 900; color: #ffffff; }
QLabel#Muted { color: #95a9c5; }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #166bea, stop:1 #063f9f); border: 1px solid #2e7df4; border-radius: 9px; color: white; padding: 10px 14px; font-weight: 900; }
QPushButton:hover { background: #176ee9; }
QPushButton#Purple { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #7735ed, stop:1 #40179e); border: 1px solid #8b5cf6; }
QPushButton#Purple:hover { background: #6d31e5; }
QPushButton#Green { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #0bbe69, stop:1 #04733f); border: 1px solid #2ee58b; }
QPushButton#Green:hover { background: #08b961; }
QPushButton#Orange { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #f49b18, stop:1 #a95800); border: 1px solid #ffb74d; }
QPushButton#Orange:hover { background: #ed8700; }
QPushButton#Red { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #ef244b, stop:1 #9b0b23); border: 1px solid #ff4968; }
QPushButton#Red:hover { background: #e51d3f; }
QPushButton#SmallRed { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #e72448, stop:1 #99091f); padding: 7px 11px; border-radius: 7px; border: 1px solid #ff526b; }
QSpinBox, QDoubleSpinBox { background: #08162a; border: 1px solid #1b3554; border-radius: 6px; padding: 6px; color: white; font-weight: 700; }
QTableWidget { background: #061224; border: 1px solid #24405f; border-radius: 8px; gridline-color: #1e3a5a; color: white; selection-background-color:#174ea6; }
QHeaderView::section { background: #0b2038; color: white; border: none; padding: 7px; font-weight: 900; }
QRadioButton { color: #eaf1ff; padding: 5px; font-weight:700; }
"""

# ========================= UTILIDADES =========================
def make_title(n, text):
    box = QHBoxLayout(); box.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lab = QLabel(f"{n}  {text}"); lab.setObjectName("Title")
    box.addWidget(lab)
    w = QWidget(); w.setLayout(box); return w

def card(title=None):
    f = QFrame(); f.setObjectName("Panel")
    l = QVBoxLayout(f); l.setContentsMargins(14, 12, 14, 12); l.setSpacing(8)
    if title:
        t = QLabel(title); t.setObjectName("Section"); l.addWidget(t)
    return f, l

def add_row(layout, text, widget):
    row = QHBoxLayout(); lab = QLabel(text); lab.setObjectName("Muted")
    row.addWidget(lab); row.addStretch(); row.addWidget(widget)
    layout.addLayout(row)

def set_item(table, r, c, text):
    it = QTableWidgetItem(str(text)); it.setTextAlignment(Qt.AlignmentFlag.AlignCenter); table.setItem(r,c,it)

def u_from_int(x, digits):
    return x / (10 ** digits)


# Aproximaciones estadísticas sin SciPy
def normal_pdf(x):
    return math.exp(-0.5*x*x)/math.sqrt(2*math.pi)

def normal_ppf(p):
    # Aproximación de Peter J. Acklam, suficiente para el proyecto
    a=[-39.69683028665376,220.9460984245205,-275.9285104469687,138.3577518672690,-30.66479806614716,2.506628277459239]
    b=[-54.47609879822406,161.5858368580409,-155.6989798598866,66.80131188771972,-13.28068155288572]
    c=[-0.007784894002430293,-0.3223964580411365,-2.400758277161838,-2.549732539343734,4.374664141464968,2.938163982698783]
    d=[0.007784695709041462,0.3224671290700398,2.445134137142996,3.754408661907416]
    plow=0.02425; phigh=1-plow
    if p < plow:
        q=math.sqrt(-2*math.log(p)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q=math.sqrt(-2*math.log(1-p)); return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q=p-0.5; r=q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)

def chi2_ppf(p, df):
    # Wilson-Hilferty
    z=normal_ppf(p)
    return df*(1-2/(9*df)+z*math.sqrt(2/(9*df)))**3

def ks_pvalue(D,n):
    lam=(math.sqrt(n)+0.12+0.11/math.sqrt(n))*D
    return max(0,min(1,2*sum(((-1)**(j-1))*math.exp(-2*j*j*lam*lam) for j in range(1,80))))

class MplCanvas(FigureCanvas):
    def __init__(self, w=4, h=2.5):
        self.fig = Figure(figsize=(w,h), dpi=100, facecolor="#081525")
        self.ax = self.fig.add_subplot(111, facecolor="#071325")
        super().__init__(self.fig)
        self.setMinimumHeight(210)
        self.style_ax()
    def style_ax(self):
        self.ax.tick_params(colors="#d6e3f3", labelsize=8)
        for s in self.ax.spines.values(): s.set_color("#243d5b")
        self.ax.grid(True, color="#1c324c", alpha=.7)
        self.fig.tight_layout()
    def clear(self):
        self.ax.clear(); self.style_ax()

@dataclass
class DataSet:
    method: str
    rows: list
    numbers: list
    seed: int
    digits: int

# ========================= FONDO =========================
class Background(QWidget):
    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        g = QLinearGradient(0,0,self.width(),self.height())
        g.setColorAt(0, QColor("#061122")); g.setColorAt(.5, QColor("#07182d")); g.setColorAt(1, QColor("#020713"))
        p.fillRect(self.rect(), g)
        p.setPen(QPen(QColor(255,255,255,18), 1))
        for x in range(0,self.width(),55): p.drawLine(x,0,x,self.height())
        for y in range(0,self.height(),55): p.drawLine(0,y,self.width(),y)

class BasePage(Background):
    def __init__(self, app):
        super().__init__(); self.app=app
    def back_btn(self, text="← Volver"):
        b=QPushButton(text); b.setObjectName("SmallRed"); b.clicked.connect(self.app.go_back); return b
    def menu_btn(self):
        b=QPushButton("← Volver al Menú"); b.setObjectName("SmallRed"); b.clicked.connect(lambda:self.app.go(0)); return b

# ========================= MENÚ =========================
class MenuPage(BasePage):
    def __init__(self, app):
        super().__init__(app)
        main=QVBoxLayout(self); main.setContentsMargins(35,25,35,25); main.addWidget(make_title("①","MENÚ PRINCIPAL"))
        center=QFrame(); center.setObjectName("Card"); center.setMaximumWidth(620); center.setMinimumHeight(430)
        l=QVBoxLayout(center); l.setAlignment(Qt.AlignmentFlag.AlignCenter); l.setSpacing(20)
        t=QLabel("Calculadora de Simulación"); t.setObjectName("Title"); t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        st=QLabel("Con Módulo de Casino - Ruleta\nOliver Calcinas"); st.setObjectName("SubTitle"); st.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l.addWidget(t); l.addWidget(st)
        grid=QGridLayout(); grid.setSpacing(25)
        buttons=[("▦\nCuadrados\nMedios","",1),("▧\nProductos\nMedios","Green",7),("⊞\nCongruencial\nLineal","Orange",8),("♣\nMontecarlo","Purple",9),("♚\nCasino\nRuleta","Red",10)]
        pos=[(0,0),(0,1),(0,2),(1,0),(1,1)]
        for (txt,obj,idx),p in zip(buttons,pos):
            b=QPushButton(txt); b.setMinimumSize(135,115); b.setFont(QFont("Segoe UI",11,QFont.Weight.Bold))
            if obj: b.setObjectName(obj)
            b.clicked.connect(lambda _,i=idx:self.app.go(i)); grid.addWidget(b,*p)
        l.addLayout(grid)
        foot=QLabel("Seleccione un módulo para comenzar"); foot.setObjectName("Muted"); foot.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(foot)
        row=QHBoxLayout(); row.addStretch(); row.addWidget(center); row.addStretch(); main.addLayout(row); main.addStretch()

# ========================= GENERADORES =========================
class GeneratorPage(BasePage):
    def __init__(self, app, method, num):
        super().__init__(app); self.method=method; self.num=num; self.dataset=None
        title={"cuadrados":"CUADRADOS MEDIOS - ENTRADA DE DATOS","productos":"PRODUCTOS MEDIOS","congruencial":"CONGRUENCIAL LINEAL"}[method]
        main=QVBoxLayout(self); main.setContentsMargins(18,12,18,12); main.addWidget(make_title(num,title))
        body=QHBoxLayout(); body.setSpacing(12)
        p,l=card("Parámetros")
        self.seed=QSpinBox(); self.seed.setRange(1,999999999); self.seed.setValue(1234)
        self.digits=QSpinBox(); self.digits.setRange(2,8); self.digits.setValue(4)
        self.n=QSpinBox(); self.n.setRange(5,1000); self.n.setValue(20)
        add_row(l,"Semilla (X0):",self.seed); add_row(l,"Cantidad de dígitos (r):",self.digits); add_row(l,"Cantidad de números (n):",self.n)
        if method=="productos":
            self.seed2=QSpinBox(); self.seed2.setRange(1,999999999); self.seed2.setValue(5678); add_row(l,"Multiplicador / X1:",self.seed2)
        if method=="congruencial":
            self.a=QSpinBox(); self.a.setRange(1,999999999); self.a.setValue(1103515245)
            self.c=QSpinBox(); self.c.setRange(0,999999999); self.c.setValue(12345)
            self.m=QSpinBox(); self.m.setRange(2,999999999); self.m.setValue(251)
            add_row(l,"Multiplicador (a):",self.a); add_row(l,"Incremento (c):",self.c); add_row(l,"Módulo (m):",self.m)
        gen=QPushButton("Generar Números" if method!="congruencial" else "Probar Números"); gen.clicked.connect(self.generate); l.addWidget(gen)
        l.addStretch(); body.addWidget(p,1)
        p2,l2=card("Números Generados")
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["i","Xi","Xi² / Producto","Medio","Ui"]); l2.addWidget(self.table)
        body.addWidget(p2,2); main.addLayout(body)
        pr,lpr=card("Pruebas Estadísticas"); row=QHBoxLayout()
        for text,idx in [("Prueba de\nPromedio",3),("Prueba de\nVarianza",4),("Chi-cuadrada",5),("Kolmogorov-\nSmirnov",6)]:
            b=QPushButton(text); b.setObjectName("Purple"); b.clicked.connect(lambda _,i=idx:self.open_test(i)); row.addWidget(b)
        bres=QPushButton("Ver Resultados"); bres.clicked.connect(lambda:self.open_test(2)); row.addWidget(bres)
        lpr.addLayout(row); main.addWidget(pr); main.addWidget(self.menu_btn(), alignment=Qt.AlignmentFlag.AlignLeft)
    def generate(self):
        seed=self.seed.value(); digits=self.digits.value(); n=self.n.value(); rows=[]; nums=[]
        if self.method=="cuadrados":
            x=seed
            for i in range(1,n+1):
                sq=x*x; s=str(sq).zfill(digits*2); start=(len(s)-digits)//2; mid=int(s[start:start+digits]); u=u_from_int(mid,digits)
                rows.append([i,x,sq,mid,round(u,6)]); nums.append(u); x=mid if mid!=0 else seed+i
        elif self.method=="productos":
            x0=seed; x1=self.seed2.value()
            for i in range(1,n+1):
                prod=x0*x1; s=str(prod).zfill(digits*2); start=(len(s)-digits)//2; mid=int(s[start:start+digits]); u=u_from_int(mid,digits)
                rows.append([i,x0,prod,mid,round(u,6)]); nums.append(u); x0,x1=x1,mid if mid!=0 else seed+i
        else:
            x=seed; a=self.a.value(); c=self.c.value(); m=self.m.value()
            for i in range(1,n+1):
                x=(a*x+c)%m; u=x/m; rows.append([i,x,"-","-",round(u,6)]); nums.append(u)
        self.dataset=DataSet(self.method,rows,nums,seed,digits); self.app.dataset=self.dataset; self.fill(rows)
    def fill(self, rows):
        self.table.setRowCount(len(rows))
        for r,row in enumerate(rows):
            for c,v in enumerate(row): set_item(self.table,r,c,v)
        self.table.resizeColumnsToContents()
    def open_test(self, idx):
        if not self.dataset: self.generate()
        self.app.return_page = {"cuadrados":1, "productos":7, "congruencial":8}.get(self.method, 1)
        self.app.go(2 if idx==2 else idx)

# ========================= RESULTADOS =========================
class ResultsPage(BasePage):
    def __init__(self,app):
        super().__init__(app); self.main=QVBoxLayout(self); self.main.setContentsMargins(18,12,18,12); self.main.addWidget(make_title("③","RESULTADOS GENERADOS + PRUEBAS"))
        body=QHBoxLayout(); left=QVBoxLayout(); right=QVBoxLayout()
        self.summary,self.ls=card("Resumen"); left.addWidget(self.summary)
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["i","Xi","Xi² / Prod.","Medio","Ui"])
        pt,lt=card("Vista de Datos (primeros 10)"); lt.addWidget(self.table); left.addWidget(pt)
        self.canvas=MplCanvas(4,2.5); pc,lc=card("Gráfico de Números Uniformes (Ui)"); lc.addWidget(self.canvas); right.addWidget(pc)
        pp,lp=card("Pruebas Disponibles");
        for text,idx in [("Prueba de Promedio",3),("Prueba de Varianza",4),("Chi-cuadrada",5),("Kolmogorov-Smirnov",6)]:
            b=QPushButton(text); b.clicked.connect(lambda _,i=idx:self.app.go(i)); lp.addWidget(b)
        right.addWidget(pp); body.addLayout(left,1); body.addLayout(right,1); self.main.addLayout(body); self.main.addWidget(self.back_btn("← Volver al Generador"), alignment=Qt.AlignmentFlag.AlignLeft)
    def showEvent(self,e):
        ds=self.app.dataset
        if not ds: return
        while self.ls.count(): self.ls.takeAt(0).widget().deleteLater() if self.ls.itemAt(0) and self.ls.itemAt(0).widget() else None
        t=QLabel(f"Método: {ds.method.title()}\nSemilla: {ds.seed}\nDígitos: {ds.digits}\nCantidad: {len(ds.numbers)}"); t.setObjectName("SubTitle"); self.ls.addWidget(t)
        rows=ds.rows[:10]; self.table.setRowCount(len(rows))
        for r,row in enumerate(rows):
            for c,v in enumerate(row): set_item(self.table,r,c,v)
        self.canvas.clear(); x=np.arange(1,len(ds.numbers)+1); self.canvas.ax.plot(x,ds.numbers,marker='o'); self.canvas.ax.set_ylim(0,1); self.canvas.ax.set_xlabel("i"); self.canvas.ax.set_ylabel("Ui"); self.canvas.draw()

# ========================= PRUEBAS =========================
class TestPage(BasePage):
    def __init__(self, app, kind, num, title):
        super().__init__(app); self.kind=kind
        main=QVBoxLayout(self); main.setContentsMargins(18,12,18,12); main.addWidget(make_title(num,title))
        self.body=QHBoxLayout(); main.addLayout(self.body); self.conclusion=QLabel(); self.conclusion.setWordWrap(True); self.conclusion.setStyleSheet("background:#006640;border-radius:10px;padding:15px;font-weight:800;")
        main.addWidget(QLabel("Conclusión")); main.addWidget(self.conclusion); main.addWidget(self.back_btn("← Volver al Generador"), alignment=Qt.AlignmentFlag.AlignLeft)
    def showEvent(self,e): self.render()
    def render(self):
        while self.body.count():
            item=self.body.takeAt(0); w=item.widget();
            if w: w.deleteLater()
        u=np.array(self.app.dataset.numbers if self.app.dataset else [random.random() for _ in range(100)]); n=len(u); alpha=.05
        data,ld=card("Datos"); add=QLabel(f"Cantidad de números (n): {n}\nNivel de significancia (α): {alpha}"); add.setObjectName("SubTitle"); ld.addWidget(add); self.body.addWidget(data,1)
        calc,lc=card("Cálculos / Resultados"); self.body.addWidget(calc,1)
        graph,lg=card("Gráfico"); can=MplCanvas(4,2.6); lg.addWidget(can); self.body.addWidget(graph,1)
        if self.kind=="promedio":
            media=float(np.mean(u)); z=(media-.5)/math.sqrt(1/(12*n)); zc=normal_ppf(1-alpha/2)
            lc.addWidget(QLabel(f"Media muestral: {media:.4f}\nMedia teórica: 0.5000\nDesv. estándar: {math.sqrt(1/(12*n)):.4f}\nZ calculado: {z:.4f}\nZ crítico: ±{zc:.4f}"))
            x=np.linspace(-3.5,3.5,400); y=np.array([normal_pdf(v) for v in x]); can.ax.plot(x,y); can.ax.axvline(-zc); can.ax.axvline(zc); can.ax.axvline(z); can.ax.fill_between(x,y,where=(x<-zc)|(x>zc),alpha=.35); can.ax.set_title("Distribución Normal", color="white"); can.draw()
            self.conclusion.setText(("Como |Z| ≤ Z crítico, se acepta H₀.\n" if abs(z)<=zc else "Como |Z| > Z crítico, se rechaza H₀.\n")+"La media de los números generados es uniforme.")
        elif self.kind=="varianza":
            var=float(np.var(u,ddof=1)); chi=(n-1)*var/(1/12); low=chi2_ppf(alpha/2,n-1); high=chi2_ppf(1-alpha/2,n-1)
            lc.addWidget(QLabel(f"Varianza muestral: {var:.4f}\nVarianza teórica: {1/12:.4f}\nχ² calculado: {chi:.4f}\nχ² crítico inferior: {low:.4f}\nχ² crítico superior: {high:.4f}"))
            x=np.linspace(0, max(high*1.4, chi*1.2),400); y=np.array([((v**((n-1)/2-1)*math.exp(-v/2))/(2**((n-1)/2)*math.gamma((n-1)/2))) if v>0 else 0 for v in x]); can.ax.plot(x,y); can.ax.axvline(low); can.ax.axvline(high); can.ax.axvline(chi); can.ax.fill_between(x,y,where=(x<low)|(x>high),alpha=.35); can.ax.set_title("Región de Aceptación", color="white"); can.draw()
            self.conclusion.setText((f"Como {low:.2f} ≤ {chi:.2f} ≤ {high:.2f}, se acepta H₀.\n" if low<=chi<=high else "Se rechaza H₀.\n")+"La varianza de los números generados es uniforme.")
        elif self.kind=="chi":
            k=10; obs,_=np.histogram(u,bins=np.linspace(0,1,k+1)); esp=n/k; chi_calc=float(np.sum((obs-esp)**2/esp)); crit=chi2_ppf(1-alpha,k-1); p=0.0
            tbl=QTableWidget(k,3); tbl.setHorizontalHeaderLabels(["Intervalo","O","E"])
            for i,o in enumerate(obs): set_item(tbl,i,0,f"{i/10:.1f}-{(i+1)/10:.1f}"); set_item(tbl,i,1,o); set_item(tbl,i,2,f"{esp:.1f}")
            lc.addWidget(QLabel(f"Intervalos: {k}\nχ² calculado: {chi_calc:.4f}\nχ² crítico: {crit:.4f}\np-valor: {p:.4f}")); lc.addWidget(tbl)
            can.ax.bar(range(k),obs); can.ax.axhline(esp); can.ax.set_title("Frecuencias Observadas y Esperadas", color="white"); can.draw()
            self.conclusion.setText((f"Como χ² = {chi_calc:.4f} < {crit:.4f}, se acepta H₀.\n" if chi_calc<crit else "Se rechaza H₀.\n")+"Los números generados se distribuyen uniformemente.")
        else:
            sorted_u=np.sort(u); ecdf=np.arange(1,n+1)/n; Dplus=np.max(ecdf-sorted_u); Dminus=np.max(sorted_u-(np.arange(n)/n)); D=max(Dplus,Dminus); dcrit=1.36/math.sqrt(n); p=ks_pvalue(D,n)
            lc.addWidget(QLabel(f"D calculado: {D:.4f}\nD crítico: {dcrit:.4f}\np-valor: {p:.4f}"))
            can.ax.plot(sorted_u,ecdf,label="F empírica"); can.ax.plot([0,1],[0,1],linestyle='--',label="F teórica"); can.ax.legend(facecolor="#071325", labelcolor="white"); can.ax.set_title("Kolmogorov-Smirnov", color="white"); can.draw()
            self.conclusion.setText((f"Como D = {D:.4f} < {dcrit:.4f}, se acepta H₀.\n" if D<dcrit else "Se rechaza H₀.\n")+"Los números generados siguen una distribución uniforme.")

# ========================= MONTECARLO =========================
class MonteCarloPage(BasePage):
    def __init__(self,app):
        super().__init__(app); self.n=QSpinBox(); self.n.setRange(100,200000); self.n.setValue(10000)
        main=QVBoxLayout(self); main.setContentsMargins(18,12,18,12); main.addWidget(make_title("⑩","MONTECARLO"))
        body=QHBoxLayout(); p,l=card("Parámetros"); add_row(l,"Cantidad de puntos:",self.n); b=QPushButton("Simular"); b.clicked.connect(self.sim); l.addWidget(b); body.addWidget(p,1)
        self.result=QLabel(); self.result.setObjectName("SubTitle"); pr,lr=card("Resultados"); lr.addWidget(self.result); body.addWidget(pr,1)
        main.addLayout(body); self.scatter=MplCanvas(4,3); ps,ls=card("Visualización"); ls.addWidget(self.scatter); main.addWidget(ps); main.addWidget(self.menu_btn(), alignment=Qt.AlignmentFlag.AlignLeft)
    def showEvent(self,e): self.sim()
    def sim(self):
        n=self.n.value(); x=np.random.rand(n); y=np.random.rand(n); inside=x*x+y*y<=1; pi=4*np.sum(inside)/n; err=abs(math.pi-pi)/math.pi*100
        self.result.setText(f"Puntos dentro del círculo: {int(np.sum(inside))}\nEstimación de π: {pi:.6f}\nError relativo: {err:.4f}%")
        self.scatter.clear(); m=min(n,5000); self.scatter.ax.scatter(x[:m][inside[:m]],y[:m][inside[:m]],s=2); self.scatter.ax.scatter(x[:m][~inside[:m]],y[:m][~inside[:m]],s=2); q=np.linspace(0,1,200); self.scatter.ax.plot(q,np.sqrt(1-q*q)); self.scatter.ax.set_aspect('equal'); self.scatter.draw()

# ========================= RULETA =========================
class RouletteWheel(QFrame):
    def __init__(self): super().__init__(); self.setMinimumHeight(330); self.angle=0
    def paintEvent(self,e):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); r=min(self.width(),self.height())-30; cx=self.width()/2; cy=self.height()/2
        p.setBrush(QColor("#5a2b0b")); p.setPen(QPen(QColor("#e8962c"),5)); p.drawEllipse(int(cx-r/2),int(cy-r/2),r,r)
        nums=37
        for i in range(nums):
            a1=(360/nums*i+self.angle)*16; p.setBrush(QColor("#0a7c3b") if i==0 else QColor("#b00018") if i%2 else QColor("#111723")); p.drawPie(int(cx-r/2+20),int(cy-r/2+20),r-40,r-40,int(a1),int(360/nums*16))
        p.setBrush(QColor("#d9aa37")); p.drawEllipse(int(cx-28),int(cy-28),56,56)

class CasinoPage(BasePage):
    def __init__(self,app):
        super().__init__(app); main=QVBoxLayout(self); main.setContentsMargins(18,12,18,12); main.addWidget(make_title("⑪","CASINO - RULETA (CONFIGURACIÓN)"))
        body=QHBoxLayout(); p,l=card("Configuración")
        self.manual=QRadioButton("Semilla manual"); self.auto=QRadioButton("Semilla automática"); self.manual.setChecked(True); l.addWidget(self.manual); l.addWidget(self.auto)
        self.seed=QSpinBox(); self.seed.setRange(1,999999); self.seed.setValue(777); self.giros=QSpinBox(); self.giros.setRange(1,1000); self.giros.setValue(50); self.saldo=QSpinBox(); self.saldo.setRange(10,100000); self.saldo.setValue(1000)
        add_row(l,"Semilla:",self.seed); add_row(l,"Número de giros:",self.giros); add_row(l,"Apuesta inicial:",self.saldo)
        b=QPushButton("Iniciar Juego"); b.setObjectName("Green"); b.clicked.connect(self.start); l.addWidget(b); body.addWidget(p,1)
        pw,lw=card(); self.wheel=RouletteWheel(); lw.addWidget(self.wheel); body.addWidget(pw,2); main.addLayout(body); main.addWidget(self.menu_btn(), alignment=Qt.AlignmentFlag.AlignLeft)
    def start(self):
        random.seed(self.seed.value() if self.manual.isChecked() else None); self.app.ruleta_conf=(self.giros.value(), self.saldo.value()); self.app.go(11)

class RoulettePage(BasePage):
    ROJOS={1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
    def __init__(self,app):
        super().__init__(app)
        main=QVBoxLayout(self); main.setContentsMargins(18,12,18,12); main.setSpacing(10)
        main.addWidget(make_title("⑫","RULETA EN JUEGO - RESULTADOS"))

        stats=QHBoxLayout(); self.giros_lbl=QLabel(); self.ultimo=QLabel(); self.color=QLabel(); self.saldo_lbl=QLabel(); self.estado=QLabel()
        for lab,name in [(self.giros_lbl,"Giros"),(self.ultimo,"Último Número"),(self.color,"Color"),(self.saldo_lbl,"Saldo Actual"),(self.estado,"Resultado")]:
            f,l=card(name); lab.setObjectName("Title"); lab.setAlignment(Qt.AlignmentFlag.AlignCenter); lab.setWordWrap(True); l.addWidget(lab); stats.addWidget(f)
        main.addLayout(stats)

        cuerpo=QHBoxLayout(); cuerpo.setSpacing(12)
        ap,al=card("Elige tu apuesta")
        self.monto=QSpinBox(); self.monto.setRange(10,10000); self.monto.setSingleStep(10); self.monto.setValue(50)
        add_row(al,"Monto por giro:",self.monto)
        self.tipo=QButtonGroup(self)
        opciones=[("Rojo",0),("Negro",1),("Par",2),("Impar",3),("1 - 18",4),("19 - 36",5),("Número exacto",6)]
        for txt,val in opciones:
            rb=QRadioButton(txt); self.tipo.addButton(rb,val); al.addWidget(rb)
            if val==0: rb.setChecked(True)
        self.numero=QSpinBox(); self.numero.setRange(0,36); self.numero.setValue(17); add_row(al,"Número exacto:",self.numero)
        ayuda=QLabel("Pago: color/par-impar/mitad = 1 a 1.\nNúmero exacto = 35 a 1.\nEl 0 solo gana con número exacto.")
        ayuda.setObjectName("Muted"); ayuda.setWordWrap(True); al.addWidget(ayuda); al.addStretch(); cuerpo.addWidget(ap,1)

        tablero,tl=card("Tablero de Ruleta")
        self.grid=QGridLayout(); self.grid.setSpacing(5); tl.addLayout(self.grid); self.make_grid(); cuerpo.addWidget(tablero,2)
        main.addLayout(cuerpo)

        btns=QHBoxLayout(); self.btn=QPushButton("◉ Girar"); self.btn.clicked.connect(self.spin); r=QPushButton("↻ Reiniciar"); r.setObjectName("Orange"); r.clicked.connect(self.reset)
        btns.addStretch(); btns.addWidget(self.btn); btns.addWidget(r); btns.addStretch(); main.addLayout(btns); main.addWidget(self.menu_btn(), alignment=Qt.AlignmentFlag.AlignLeft)
    def showEvent(self,e):
        if not hasattr(self, "money"):
            self.reset()
    def make_grid(self):
        nums=[[3,6,9,12,15,18,21,24,27,30,33,36],[2,5,8,11,14,17,20,23,26,29,32,35],[1,4,7,10,13,16,19,22,25,28,31,34]]
        zero=QLabel("0"); zero.setAlignment(Qt.AlignmentFlag.AlignCenter); zero.setStyleSheet("background:#078c49;border-radius:8px;padding:20px;font-size:18px;font-weight:900;"); self.grid.addWidget(zero,0,0,3,1)
        for r,row in enumerate(nums):
            for c,n in enumerate(row):
                bg="#af1128" if n in self.ROJOS else "#111827"
                lab=QLabel(str(n)); lab.setAlignment(Qt.AlignmentFlag.AlignCenter); lab.setStyleSheet(f"background:{bg};border:1px solid #43556f;border-radius:5px;padding:10px;font-weight:900;"); self.grid.addWidget(lab,r,c+1)
        extras=[("1st 12",0,13,4),("2nd 12",0,17,4),("3rd 12",0,21,4),("1 - 18",3,1,3),("Par",3,4,3),("Rojo",3,7,3),("Negro",3,10,3),("Impar",3,13,3),("19 - 36",3,16,3)]
        for txt,row,col,span in extras:
            lab=QLabel(txt); lab.setAlignment(Qt.AlignmentFlag.AlignCenter); lab.setStyleSheet("background:#08162a;border:1px solid #43556f;border-radius:5px;padding:9px;font-weight:900;"); self.grid.addWidget(lab,row,col,1,span)
    def reset(self):
        self.total,self.money=getattr(self.app,'ruleta_conf',(50,1000)); self.count=0; self.num=None; self.estado.setText("Listo"); self.update_labels()
    def color_num(self,n):
        if n==0: return "Verde"
        return "Rojo" if n in self.ROJOS else "Negro"
    def apuesta_texto(self):
        bid=self.tipo.checkedId()
        return ["Rojo","Negro","Par","Impar","1 - 18","19 - 36","Número exacto"][bid]
    def gana(self,n):
        bid=self.tipo.checkedId()
        if bid==0: return n in self.ROJOS
        if bid==1: return n!=0 and n not in self.ROJOS
        if bid==2: return n!=0 and n%2==0
        if bid==3: return n%2==1
        if bid==4: return 1<=n<=18
        if bid==5: return 19<=n<=36
        if bid==6: return n==self.numero.value()
        return False
    def spin(self):
        if self.count>=self.total:
            self.estado.setText("Juego finalizado")
            return
        apuesta=self.monto.value()
        if apuesta>self.money:
            self.estado.setText("Saldo insuficiente")
            return
        n=random.randint(0,36); self.num=n; self.count+=1
        win=self.gana(n)
        pago=35 if self.tipo.checkedId()==6 else 1
        if win:
            ganancia=apuesta*pago
            self.money += ganancia
            self.estado.setText(f"GANASTE +{ganancia} Bs\nApostaste a {self.apuesta_texto()}")
        else:
            self.money -= apuesta
            self.estado.setText(f"PERDISTE -{apuesta} Bs\nApostaste a {self.apuesta_texto()}")
        self.update_labels()
    def update_labels(self):
        self.giros_lbl.setText(f"{self.count} / {self.total}")
        self.ultimo.setText("-" if self.num is None else str(self.num))
        self.color.setText("-" if self.num is None else self.color_num(self.num))
        self.saldo_lbl.setText(f"{self.money} Bs")

# ========================= APP =========================
class App(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle(APP_TITLE); self.resize(1280,820); self.dataset=None
        self.stack=QStackedWidget(); self.setCentralWidget(self.stack); self.setStyleSheet(STYLE); self.return_page=1
        self.pages=[MenuPage(self), GeneratorPage(self,"cuadrados","②"), ResultsPage(self), TestPage(self,"promedio","④","PRUEBA DE PROMEDIO"), TestPage(self,"varianza","⑤","PRUEBA DE VARIANZA"), TestPage(self,"chi","⑥","PRUEBA CHI-CUADRADA"), TestPage(self,"ks","⑦","PRUEBA KOLMOGOROV-SMIRNOV"), GeneratorPage(self,"productos","⑧"), GeneratorPage(self,"congruencial","⑨"), MonteCarloPage(self), CasinoPage(self), RoulettePage(self)]
        for p in self.pages: self.stack.addWidget(p)
    def go(self,i):
        if i in [1,7,8]:
            self.return_page = i
        if i in [2,3,4,5,6] and not self.dataset:
            self.return_page = 1
            self.pages[1].generate()
        self.stack.setCurrentIndex(i)
    def go_back(self):
        self.stack.setCurrentIndex(getattr(self, "return_page", 1))

if __name__ == '__main__':
    app=QApplication(sys.argv); app.setStyle("Fusion"); w=App(); w.show(); sys.exit(app.exec())
