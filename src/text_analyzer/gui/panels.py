"""Reusable CustomTkinter UI components for Text Analyzer Pro."""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from text_analyzer.gui import theme


class KpiCard(ctk.CTkFrame):
    """Compact summary card showing a metric label, value, and optional subtitle."""

    def __init__(self, master: ctk.CTkBaseClass, label: str, initial: str = "—") -> None:
        super().__init__(
            master,
            fg_color=theme.BG_CARD,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=10,
        )
        self.grid_columnconfigure(0, weight=1)

        self._label = ctk.CTkLabel(
            self,
            text=label.upper(),
            font=theme.FONT_KPI_LABEL,
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self._label.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 2))

        self._value = ctk.CTkLabel(
            self,
            text=initial,
            font=theme.FONT_KPI_VALUE,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        self._value.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 2))

        self._subtitle = ctk.CTkLabel(
            self,
            text="",
            font=theme.FONT_SMALL,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        )
        self._subtitle.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 10))

    def set_value(
        self,
        value: str,
        *,
        subtitle: str = "",
        value_color: str | None = None,
    ) -> None:
        """Update the displayed KPI value, subtitle, and optional accent color."""
        self._value.configure(
            text=value,
            text_color=value_color or theme.TEXT_PRIMARY,
        )
        self._subtitle.configure(text=subtitle)


class ChartFrame(ctk.CTkFrame):
    """Container that safely renders and replaces an embedded Matplotlib canvas."""

    def __init__(self, master: ctk.CTkBaseClass) -> None:
        super().__init__(
            master,
            fg_color=theme.BG_SURFACE,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=10,
        )
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._chart_canvas: FigureCanvasTkAgg | None = None
        self._placeholder = ctk.CTkLabel(
            self,
            text="Run an analysis to display chart visualizations.",
            font=theme.FONT_BODY,
            text_color=theme.TEXT_SECONDARY,
        )
        self._placeholder.grid(row=0, column=0, padx=20, pady=20)

    @property
    def has_chart(self) -> bool:
        """Return True when a Matplotlib canvas is currently displayed."""
        return self._chart_canvas is not None

    def clear(self) -> None:
        """Remove any active Matplotlib canvas and restore the placeholder."""
        if self._chart_canvas is not None:
            widget = self._chart_canvas.get_tk_widget()
            widget.destroy()
            self._chart_canvas = None
        self._placeholder.grid(row=0, column=0, padx=20, pady=20)

    def set_figure(self, figure: Figure) -> None:
        """Render a Matplotlib Figure inside this frame, replacing any prior chart."""
        if self._chart_canvas is not None:
            self._chart_canvas.get_tk_widget().destroy()
            self._chart_canvas = None
        self._placeholder.grid_forget()

        canvas = FigureCanvasTkAgg(figure, master=self)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.configure(background=theme.BG_SURFACE, highlightthickness=0)
        widget.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self._chart_canvas = canvas


class SectionTextBox(ctk.CTkTextbox):
    """Read-only formatted text area for detailed analysis output."""

    def __init__(self, master: ctk.CTkBaseClass, height: int = 200) -> None:
        super().__init__(
            master,
            height=height,
            font=theme.FONT_MONO,
            state="disabled",
            fg_color=theme.BG_INPUT,
            text_color=theme.TEXT_PRIMARY,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=10,
            wrap="word",
        )

    def set_text(self, content: str) -> None:
        """Replace the textbox contents while keeping it read-only."""
        self.configure(state="normal")
        self.delete("1.0", "end")
        self.insert("1.0", content)
        self.configure(state="disabled")
