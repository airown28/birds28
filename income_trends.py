# This is the income_trends.py (Do not remove line)

import sys
from datetime import date, timedelta

from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QFrame,
    QComboBox, QGridLayout, QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QSize

from PyQt5.QtGui import QPixmap, QIcon, QColor

import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from db import get_db_connection


NAV_BTN_STYLE = """
QPushButton {
    background-color: #E8D28C;
    color: #222222;
    font-size: 15px;
    border-radius: 8px;
    font-weight: bold;
    border: none;
    padding: 4px 14px;
}
QPushButton:hover { background-color: #D9BE70; }
"""

BLUE_BTN_STYLE = """
QPushButton {
    background-color: #34699A;
    color: white;
    font-size: 13px;
    border-radius: 10px;
    padding: 4px 10px;
    font-weight: bold;
    border: none;
}
QPushButton:hover { background-color: #2a567a; }
"""


CHART_COLORS = [
    "#34699A", "#c0392b", "#1e7f3f",
    "#e67e22", "#8e44ad", "#16a085", "#2c3e50",
    "#E8D28C",
]


def drop_shadow(widget, blur=25, x=3, y=3, alpha=150):
    fx = QGraphicsDropShadowEffect()
    fx.setBlurRadius(blur)
    fx.setXOffset(x)
    fx.setYOffset(y)
    fx.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(fx)
    return fx


class IncomeTrendsPage(QWidget):
    def __init__(self, switch_callback=None):
        super().__init__()
        self.switch_callback = switch_callback

        self.setWindowTitle("Hyped Mangoes — Income Trends")
        self.showMaximized()
        self.setStyleSheet("QWidget { background-color: #DED6B2; font-family: 'Segoe UI'; }")

        self._build_ui()
        self._load_and_plot()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Top bar
        top_bar = QFrame()
        top_bar.setFixedHeight(80)
        top_bar.setStyleSheet("background-color: #DED6B2;")
        tbl = QHBoxLayout(top_bar)
        tbl.setContentsMargins(24, 0, 24, 0)
        tbl.setSpacing(10)

        logo = QLabel()
        px = QPixmap("hypedmangologo.png")
        if not px.isNull():
            logo.setPixmap(px.scaled(160, 65, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo.setText("🥭 Hyped Mangoes")
            logo.setStyleSheet("font-size: 20px; font-weight: bold; color: #2b2b2b;")

        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(8)

        for label, icon_path, page_key in [
            ("TRANSACTIONS", "TRANSACTION.png", "pos"),
            ("REPORT",        "report.png",      "report"),
            ("INVENTORY",     "inventory.png",   "inventory"),
        ]:
            btn = QPushButton(label)
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(18, 18))
            btn.setFixedSize(160, 36)
            btn.setStyleSheet(NAV_BTN_STYLE)
            _k = page_key
            btn.clicked.connect(lambda checked, k=_k: self.switch_callback(k) if self.switch_callback else None)
            drop_shadow(btn, blur=18, alpha=100)
            nav_layout.addWidget(btn)

        tbl.addWidget(logo)
        tbl.addStretch()
        tbl.addLayout(nav_layout)
        tbl.addStretch()
        root.addWidget(top_bar)

        sep = QFrame()
        sep.setFixedHeight(2)
        sep.setStyleSheet("background-color: #c8b87a;")
        root.addWidget(sep)

        # Content area
        content_area = QWidget()
        content_area.setStyleSheet("background-color: #EFE9D1;")
        content_grid = QGridLayout(content_area)
        content_grid.setContentsMargins(24, 20, 24, 20)
        content_grid.setSpacing(18)
        root.addWidget(content_area, stretch=1)

        # Controls row
        controls_panel = self._make_panel()
        drop_shadow(controls_panel, blur=25, alpha=110)
        controls_panel.setFixedHeight(92)
        controls_layout = QHBoxLayout(controls_panel)
        controls_layout.setContentsMargins(18, 14, 18, 14)
        controls_layout.setSpacing(14)

        title = QLabel("INCOME TREND ANALYSIS")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2b2b2b; background: transparent;")
        controls_layout.addWidget(title)

        controls_layout.addStretch(1)

        self.range_combo = QComboBox()
        self.range_combo.addItems([
            "Last 7 days",
            "Last 30 days",
            "Last 90 days",
            "Custom (last 180 days)",
        ])
        self.range_combo.setFixedHeight(36)
        self.range_combo.setStyleSheet(
            "QComboBox { background-color: white; border: 2px solid #d6d2c4; border-radius: 10px; padding: 4px 10px; font-size: 13px; color: #2c3e50; }"
            "QComboBox:focus { border: 2px solid #34699A; }"
            "QComboBox QAbstractItemView { background-color: white; selection-background-color: #34699A; selection-color: white; }"
        )

        self.ma_combo = QComboBox()
        self.ma_combo.addItems([
            "No moving average",
            "3-day moving average",
            "7-day moving average",
        ])
        self.ma_combo.setFixedHeight(36)
        self.ma_combo.setStyleSheet(
            "QComboBox { background-color: white; border: 2px solid #d6d2c4; border-radius: 10px; padding: 4px 10px; font-size: 13px; color: #2c3e50; }"
            "QComboBox:focus { border: 2px solid #34699A; }"
            "QComboBox QAbstractItemView { background-color: white; selection-background-color: #34699A; selection-color: white; }"
        )

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setFixedHeight(36)
        refresh_btn.setStyleSheet(BLUE_BTN_STYLE)
        refresh_btn.clicked.connect(self._load_and_plot)
        drop_shadow(refresh_btn, blur=12, alpha=80)

        controls_layout.addWidget(QLabel("Range:") )
        controls_layout.addWidget(self.range_combo)
        controls_layout.addWidget(QLabel("MA:") )
        controls_layout.addWidget(self.ma_combo)
        controls_layout.addWidget(refresh_btn)

        content_grid.addWidget(controls_panel, 0, 0, 1, 2)

        # Line chart
        line_panel = self._make_panel()
        drop_shadow(line_panel, blur=25, alpha=110)
        line_panel.setMinimumHeight(420)
        line_layout = QVBoxLayout(line_panel)
        line_layout.setContentsMargins(16, 14, 16, 14)
        line_layout.setSpacing(8)

        line_title = QLabel("Daily Income (orders.total)")
        line_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2b2b2b; background: transparent;")
        line_layout.addWidget(line_title)

        self.line_canvas = FigureCanvas(Figure(figsize=(9, 3.8), facecolor="#FFFFFF"))
        self.line_canvas.setStyleSheet("border-radius: 8px;")
        line_layout.addWidget(self.line_canvas)

        content_grid.addWidget(line_panel, 1, 0)

        # Monthly bar chart
        monthly_panel = self._make_panel()
        drop_shadow(monthly_panel, blur=25, alpha=110)
        monthly_panel.setMinimumHeight(420)
        monthly_layout = QVBoxLayout(monthly_panel)
        monthly_layout.setContentsMargins(16, 14, 16, 14)
        monthly_layout.setSpacing(8)

        monthly_title = QLabel("Monthly Income (last 12 months)")
        monthly_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2b2b2b; background: transparent;")
        monthly_layout.addWidget(monthly_title)

        self.monthly_canvas = FigureCanvas(Figure(figsize=(6.7, 3.8), facecolor="#FFFFFF"))
        self.monthly_canvas.setStyleSheet("border-radius: 8px;")
        monthly_layout.addWidget(self.monthly_canvas)

        content_grid.addWidget(monthly_panel, 1, 1)

        content_grid.setColumnStretch(0, 1)
        content_grid.setColumnStretch(1, 1)

    def _make_panel(self):
        panel = QFrame()
        panel.setStyleSheet("QFrame { background-color: white; border-radius: 14px; }")
        return panel

    def _get_range_days(self):
        idx = self.range_combo.currentIndex()
        if idx == 0:
            return 7
        if idx == 1:
            return 30
        if idx == 2:
            return 90
        return 180

    def _get_ma_window(self):
        txt = self.ma_combo.currentText()
        if "3-day" in txt:
            return 3
        if "7-day" in txt:
            return 7
        return 0

    def _load_and_plot(self):
        days = self._get_range_days()
        ma_window = self._get_ma_window()

        end_day = date.today()
        start_day = end_day - timedelta(days=days - 1)

        daily = {}
        try:
            db = get_db_connection()
            cur = db.cursor(dictionary=True)
            cur.execute(
                """
                SELECT DATE(created_at) AS day, COALESCE(SUM(total), 0) AS day_total
                FROM orders
                WHERE created_at >= %s AND created_at < %s
                GROUP BY DATE(created_at)
                ORDER BY day
                """,
                (start_day.isoformat(), (end_day + timedelta(days=1)).isoformat()),
            )
            for row in cur.fetchall():
                daily[str(row["day"])] = float(row["day_total"])
            db.close()
        except Exception as err:
            print(f"[IncomeTrends] DB load failed: {err}")

        # Fill missing dates
        dates = []
        values = []
        for i in range(days):
            d = (start_day + timedelta(days=i)).isoformat()
            dates.append(d)
            values.append(daily.get(d, 0.0))

        # Plot line
        self._plot_line(dates, values, ma_window)
        self._plot_monthly()

    def _plot_line(self, dates, values, ma_window):
        fig = self.line_canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        ax.set_facecolor("#FFFFFF")
        fig.patch.set_facecolor("#FFFFFF")

        if not values or sum(values) == 0:
            ax.text(0.5, 0.5, "No income recorded yet", ha="center", va="center", fontsize=13, color="#aaa")
            ax.axis("off")
            self.line_canvas.draw()
            return

        x = list(range(len(dates)))
        ax.plot(x, values, color=CHART_COLORS[0], linewidth=2.5, marker="o", markersize=3)
        ax.set_title("")
        ax.set_ylabel("Income (₱)")

        # MA overlay
        if ma_window and len(values) >= ma_window:
            ma = []
            for i in range(len(values)):
                start = max(0, i - ma_window + 1)
                window = values[start:i + 1]
                ma.append(sum(window) / len(window) if window else 0)
            ax.plot(x, ma, color="#b87c0e", linewidth=2.2, linestyle="--")

        # x ticks (sparse)
        step = max(1, len(dates) // 8)
        ticks = [i for i in range(len(dates)) if i % step == 0 or i == len(dates) - 1]
        ax.set_xticks(ticks)
        ax.set_xticklabels([dates[i] for i in ticks], rotation=30, ha="right", fontsize=8)

        ax.grid(True, axis="y", color="#ede9dc", linestyle="--", linewidth=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)

        fig.tight_layout()
        self.line_canvas.draw()

    def _plot_monthly(self):
        monthly = {}
        # last 12 months
        today = date.today()
        # Approx start = first day 11 months back
        start_month = (today.replace(day=1) - timedelta(days=1)).replace(day=1)  # prev month first
        # go back 11 more months
        for _ in range(11):
            start_month = (start_month.replace(day=1) - timedelta(days=1)).replace(day=1)

        try:
            db = get_db_connection()
            cur = db.cursor(dictionary=True)
            cur.execute(
                """
                SELECT DATE_FORMAT(created_at, '%%Y-%%m') AS month_key,
                       COALESCE(SUM(total), 0) AS month_total
                FROM orders
                WHERE created_at >= %s
                GROUP BY DATE_FORMAT(created_at, '%%Y-%%m')
                ORDER BY month_key
                """,
                (start_month.isoformat(),),
            )
            for row in cur.fetchall():
                monthly[str(row["month_key"])] = float(row["month_total"])
            db.close()
        except Exception as err:
            print(f"[IncomeTrends] monthly DB load failed: {err}")

        # Ensure continuous month labels
        # Build keys from start_month to current month
        labels = []
        vals = []

        # compute month sequence
        y, m = start_month.year, start_month.month
        while (y, m) <= (today.year, today.month):
            key = f"{y:04d}-{m:02d}"
            labels.append(key)
            vals.append(monthly.get(key, 0.0))
            m += 1
            if m == 13:
                m = 1
                y += 1

        fig = self.monthly_canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        ax.set_facecolor("#FFFFFF")
        fig.patch.set_facecolor("#FFFFFF")

        if not vals or sum(vals) == 0:
            ax.text(0.5, 0.5, "No monthly income yet", ha="center", va="center", fontsize=13, color="#aaa")
            ax.axis("off")
            self.monthly_canvas.draw()
            return

        x = list(range(len(labels)))
        bars = ax.bar(x, vals, color="#34699A", edgecolor="white", linewidth=1.2)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
        ax.set_ylabel("Income (₱)")
        ax.grid(True, axis="y", color="#ede9dc", linestyle="--", linewidth=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)

        # value labels
        maxv = max(vals) if vals else 1
        for i, v in enumerate(vals):
            ax.text(i, v + maxv * 0.01, f"₱{v:,.0f}", ha="center", va="bottom", fontsize=8, color="#2b2b2b", fontweight="bold")

        fig.tight_layout()
        self.monthly_canvas.draw()


if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    w = IncomeTrendsPage()
    w.show()
    sys.exit(app.exec_())

