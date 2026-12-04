from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class CollapsibleSection(ttk.Frame):
    """A focusable section whose content is hidden without destroying its widgets."""

    def __init__(self, master: tk.Misc, title: str, summary: str = '') -> None:
        super().__init__(master)
        self._title = title
        self._summary = summary
        self._expanded = False

        self.header = ttk.Button(self, command=self.toggle, takefocus=True)
        self.header.pack(fill='x')
        self.content = ttk.Frame(self)
        self._update_header()

    @property
    def expanded(self) -> bool:
        return self._expanded

    def set_summary(self, text: str) -> None:
        self._summary = text
        self._update_header()

    def toggle(self) -> None:
        self.set_expanded(not self._expanded)

    def set_expanded(self, expanded: bool) -> None:
        self._expanded = expanded
        if expanded:
            self.content.pack(fill='x')
        else:
            self.content.pack_forget()
        self._update_header()

    def _update_header(self) -> None:
        arrow = '▼' if self._expanded else '▶'
        summary = '' if self._expanded or not self._summary else f'  {self._summary}'
        self.header.configure(text=f'{arrow}  {self._title}{summary}')
