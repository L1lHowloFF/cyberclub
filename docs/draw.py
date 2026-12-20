"""Вспомогательные функции для построения схем (matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, Circle  # noqa: E402

plt.rcParams["font.family"] = ["Times New Roman", "Cambria Math", "DejaVu Sans"]
plt.rcParams["font.size"] = 11
LW = 1.2
FS = 10.5


def canvas(w, h, scale=1.0):
    fig, ax = plt.subplots(figsize=(w * scale, h * scale))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, path, dpi=200):
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.05, facecolor="white")
    plt.close(fig)


def text(ax, x, y, s, fs=FS, **kw):
    ax.text(x, y, s, ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), fontsize=fs,
            zorder=5, **kw)


# --- элементы блок-схем по ГОСТ 19.701-90 --------------------------------
def terminator(ax, x, y, s, w=2.2, h=0.6, fs=FS):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def process(ax, x, y, s, w=3.2, h=0.8, fs=FS):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def predefined(ax, x, y, s, w=3.2, h=0.8, fs=FS):
    process(ax, x, y, s, w, h, fs)
    d = 0.18
    for xx in (x - w / 2 + d, x + w / 2 - d):
        ax.plot([xx, xx], [y - h / 2, y + h / 2], color="black", lw=LW, zorder=4)


def data(ax, x, y, s, w=3.4, h=0.8, fs=FS):
    k = 0.3
    pts = [(x - w / 2 + k, y + h / 2), (x + w / 2 + k, y + h / 2),
           (x + w / 2 - k, y - h / 2), (x - w / 2 - k, y - h / 2)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def decision(ax, x, y, s, w=3.0, h=1.2, fs=FS):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def loop_begin(ax, x, y, s, w=3.2, h=0.8, fs=FS):
    k = 0.3
    pts = [(x - w / 2 + k, y + h / 2), (x + w / 2 - k, y + h / 2), (x + w / 2, y + h / 2 - k),
           (x + w / 2, y - h / 2), (x - w / 2, y - h / 2), (x - w / 2, y + h / 2 - k)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def loop_end(ax, x, y, s, w=3.2, h=0.8, fs=FS):
    k = 0.3
    pts = [(x - w / 2, y + h / 2), (x + w / 2, y + h / 2), (x + w / 2, y - h / 2 + k),
           (x + w / 2 - k, y - h / 2), (x - w / 2 + k, y - h / 2), (x - w / 2, y - h / 2 + k)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def line(ax, pts, arrow=True, label=None, lpos=None, fs=FS - 1, dashed=False, color="black",
         lw=LW, head=0.13):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, zorder=2, ls="--" if dashed else "-")
    if arrow:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ax.annotate("", xy=(x1, y1), xytext=(x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.5),
                    arrowprops=dict(arrowstyle=f"-|>,head_length={head * 4},head_width={head * 2}",
                                    color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=2)
    if label:
        lx, ly = lpos if lpos else pts[0]
        text(ax, lx, ly, label, fs, bbox=dict(fc="white", ec="none", pad=0.5))


# --- элементы BPMN 2.0 ---------------------------------------------------
def b_task(ax, x, y, s, w=2.4, h=1.0, fs=FS - 1, system=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.15",
                                fc="#eef4fb" if system else "white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, s, fs)


def b_event(ax, x, y, kind="start", s=None, r=0.28, fs=FS - 1):
    lw = {"start": 1.2, "end": 3.0, "inter": 1.2}[kind]
    ax.add_patch(Circle((x, y), r, fc="white", ec="black", lw=lw, zorder=3))
    if kind == "inter":
        ax.add_patch(Circle((x, y), r - 0.06, fc="none", ec="black", lw=1.0, zorder=4))
    if s:
        text(ax, x, y - r - 0.28, s, fs)


def b_gateway(ax, x, y, s=None, d=0.4, fs=FS - 1, mark="X"):
    pts = [(x, y + d), (x + d, y), (x, y - d), (x - d, y)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=LW, zorder=3))
    text(ax, x, y, mark, fs + 1, fontweight="bold")
    if s:
        text(ax, x, y + d + 0.25, s, fs)


def b_data(ax, x, y, s, w=0.5, h=0.65, fs=FS - 1.5):
    f = 0.15
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2 - f),
           (x + w / 2 - f, y + h / 2), (x - w / 2, y + h / 2)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="black", lw=1.0, zorder=3))
    text(ax, x, y - h / 2 - 0.25, s, fs)


# --- таблица-сущность (ER / UML) ---------------------------------------------
def entity(ax, x, y, title, rows, w=3.6, rh=0.36, fs=FS - 1.5, title_fs=None, sep_after=None,
           header_fc="#dde7f3"):
    """Прямоугольник с заголовком и строками; (x, y) — левый верхний угол. Возвращает высоту."""
    h = rh * (len(rows) + 1) + 0.1
    ax.add_patch(Rectangle((x, y - h), w, h, fc="white", ec="black", lw=LW, zorder=3))
    ax.add_patch(Rectangle((x, y - rh), w, rh, fc=header_fc, ec="black", lw=LW, zorder=3))
    text(ax, x + w / 2, y - rh / 2, title, title_fs or fs + 0.5, fontweight="bold")
    for i, r in enumerate(rows):
        yy = y - rh * (i + 1.5) - 0.05
        text(ax, x + 0.1, yy, r, fs, ha="left")
    if sep_after is not None:
        for k in ([sep_after] if isinstance(sep_after, int) else sep_after):
            yy = y - rh * (k + 1) - 0.05
            ax.plot([x, x + w], [yy, yy], color="black", lw=0.8, zorder=4)
    return h
