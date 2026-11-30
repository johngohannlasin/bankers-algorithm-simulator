"""
Banker's Algorithm Simulator
Mix n' Match
PT 101 - Platform Technologies

A graphical application for simulating the Banker's Algorithm
and evaluating system states using the Safety Algorithm.

Application Features:
1. Problem Setup
2. Need Calculation
3. Available Resources Calculation
4. Safety Check
5. Safety Computation Summary

Developed using Python and Tkinter.
"""

import tkinter as tk
from tkinter import ttk, messagebox


# =============================================================================
# 1. BANKER'S ALGORITHM CORE FUNCTIONS
# =============================================================================


def _is_nonnegative_integer(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def validate_input_data(total, allocation, maximum):
    if not isinstance(total, (list, tuple)) or not total:
        raise ValueError("Enter at least one Total Resources value.")
    if not isinstance(allocation, (list, tuple)) or not allocation:
        raise ValueError("Enter at least one process in the Allocation Matrix.")
    if not isinstance(maximum, (list, tuple)):
        raise ValueError("The Max Matrix must be a valid matrix.")

    process_count = len(allocation)
    resource_count = len(total)
    if len(maximum) != process_count:
        raise ValueError("Allocation and Max must have the same number of processes.")

    for r, value in enumerate(total):
        if not _is_nonnegative_integer(value):
            raise ValueError(f"Total Resources for resource {r + 1} must be a nonnegative whole number.")

    for matrix_name, matrix in (("Allocation", allocation), ("Max", maximum)):
        for p, row in enumerate(matrix):
            if not isinstance(row, (list, tuple)) or len(row) != resource_count:
                raise ValueError(f"{matrix_name} row P{p} must contain exactly {resource_count} values.")
            for r, value in enumerate(row):
                if not _is_nonnegative_integer(value):
                    raise ValueError(f"{matrix_name} value for P{p}, resource {r + 1} must be a nonnegative whole number.")

    for p in range(process_count):
        for r in range(resource_count):
            if allocation[p][r] > maximum[p][r]:
                raise ValueError(f"Allocation cannot be greater than Max for P{p}, resource {r + 1}.")
            if maximum[p][r] > total[r]:
                raise ValueError(f"Max claim for P{p}, resource {r + 1} cannot exceed Total Resources for that resource.")

    total_allocated = [sum(allocation[p][r] for p in range(process_count)) for r in range(resource_count)]
    for r, allocated in enumerate(total_allocated):
        if allocated > total[r]:
            raise ValueError(f"Total Allocation for resource {r + 1} ({allocated}) exceeds Total Resources ({total[r]}).")

    return process_count, resource_count


def compute_resource_values(total, allocation, maximum):
    process_count, resource_count = validate_input_data(total, allocation, maximum)
    total_allocated = [sum(allocation[p][r] for p in range(process_count)) for r in range(resource_count)]
    available = [total[r] - total_allocated[r] for r in range(resource_count)]
    need = [[maximum[p][r] - allocation[p][r] for r in range(resource_count)] for p in range(process_count)]
    return total_allocated, available, need


def run_safety_algorithm(allocation, need, available):
    if not isinstance(allocation, (list, tuple)) or not allocation:
        raise ValueError("Allocation must contain at least one process.")
    if not isinstance(need, (list, tuple)) or len(need) != len(allocation):
        raise ValueError("Allocation and Need must have the same process count.")
    if not isinstance(available, (list, tuple)) or not available:
        raise ValueError("Available must contain at least one resource value.")

    process_count = len(allocation)
    resource_count = len(available)
    if any(not _is_nonnegative_integer(v) for v in available):
        raise ValueError("Available resource values must be nonnegative whole numbers.")

    for name, matrix in (("Allocation", allocation), ("Need", need)):
        for p, row in enumerate(matrix):
            if not isinstance(row, (list, tuple)) or len(row) != resource_count:
                raise ValueError(f"{name} row P{p} must contain exactly {resource_count} values.")
            if any(not _is_nonnegative_integer(v) for v in row):
                raise ValueError(f"{name} row P{p} must contain nonnegative whole numbers.")

    work = list(available)
    finish = [False] * process_count
    sequence = []
    checks = []
    trace = [{
        "iteration": "Initial",
        "work_before": tuple(work),
        "process": "—",
        "released": "—",
        "work_after": tuple(work),
    }]

    while not all(finish):
        found_process = False
        for p in range(process_count):
            if finish[p]:
                continue

            passed = all(need[p][r] <= work[r] for r in range(resource_count))
            check = {
                "step": len(checks) + 1,
                "process": f"P{p}",
                "need": tuple(need[p]),
                "work": tuple(work),
                "allocation": tuple(allocation[p]),
                "passed": passed,
                "work_after": None,
            }

            if passed:
                work_before = tuple(work)
                released = tuple(allocation[p])
                work = [work[r] + allocation[p][r] for r in range(resource_count)]
                finish[p] = True
                sequence.append(f"P{p}")
                check["work_after"] = tuple(work)
                trace.append({
                    "iteration": len(sequence),
                    "work_before": work_before,
                    "process": f"P{p}",
                    "released": released,
                    "work_after": tuple(work),
                })
                found_process = True

            checks.append(check)
            if found_process:
                break  

        if not found_process:
            break  

    unfinished = [f"P{p}" for p, done in enumerate(finish) if not done]
    return {
        "safe": all(finish),
        "sequence": sequence,
        "finish": finish,
        "final_work": tuple(work),
        "trace": trace,
        "checks": checks,
        "unfinished": unfinished,
    }


# =============================================================================
# 2. GRAPHICAL USER INTERFACE
# =============================================================================


MAX_SUMMARY_ROWS = 11  


class BankersAlgorithmSimulator:
    BG = "#edf2f4"
    NAVY = "#142b3b"
    NAVY_LIGHT = "#1d4052"
    TEAL = "#087f8c"
    TEAL_DARK = "#06636d"
    TEXT = "#20323d"
    MUTED = "#607681"
    WHITE = "#ffffff"
    BORDER = "#d5e0e5"
    PANEL = "#f5f8f9"
    GREEN_BG = "#e1f4ed"
    GREEN_FG = "#12664a"
    RED_BG = "#fde9e7"
    RED_FG = "#a3312a"
    AMBER_BG = "#fff4dc"
    AMBER_FG = "#805711"

    MAX_PROCESSES = 10
    MAX_RESOURCES = 6

    def __init__(self, root):
        self.root = root
        self.root.title("Banker's Algorithm Simulator | PT 101")
        self.root.geometry("1440x900")
        self.root.minsize(1050, 700)
        self.root.configure(bg=self.BG)

        self.total_entries = []
        self.allocation_entries = []
        self.max_entries = []
        self._updating_fields = False
        self._has_current_result = False

        self.process_count_var = tk.StringVar(value="5")
        self.resource_count_var = tk.StringVar(value="3")

        self._configure_styles()
        self._build_header()
        self._build_notebook()
        self.generate_input_tables(initial=True)

    # ------------------------------------------------------------------
    # STYLE CONFIGURATION AND COMMON WIDGETS
    # ------------------------------------------------------------------

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=self.WHITE)
        style.configure("App.TFrame", background=self.BG)
        style.configure("Card.TFrame", background=self.WHITE)
        style.configure("TLabel", background=self.WHITE, foreground=self.TEXT, font=("Segoe UI", 11))
        style.configure("Muted.TLabel", background=self.WHITE, foreground=self.MUTED, font=("Segoe UI", 11))
        style.configure("Section.TLabelframe", background=self.WHITE, bordercolor=self.BORDER, padding=12)
        style.configure("Section.TLabelframe.Label", background=self.WHITE, foreground=self.NAVY, font=("Segoe UI", 11, "bold"))
        style.configure("TButton", font=("Segoe UI", 11, "bold"), padding=(12, 10))
        style.configure("Accent.TButton", background=self.TEAL, foreground=self.WHITE, borderwidth=0)
        style.map("Accent.TButton", background=[("active", self.TEAL_DARK), ("pressed", self.TEAL_DARK)])
        style.configure("Secondary.TButton", background="#e7eef1", foreground=self.NAVY, borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#d9e5e9"), ("pressed", "#d9e5e9")])
        style.configure("Treeview", background=self.WHITE, fieldbackground=self.WHITE, foreground=self.TEXT, rowheight=38, font=("Segoe UI", 11), bordercolor=self.BORDER)
        style.configure("Treeview.Heading", background=self.NAVY_LIGHT, foreground=self.WHITE, font=("Segoe UI", 11, "bold"), padding=(9, 11))
        style.map("Treeview", background=[("selected", "#cde9e9")], foreground=[("selected", self.NAVY)])
        style.configure("TNotebook", background=self.WHITE, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 12), font=("Segoe UI", 11, "bold"))

    def _build_header(self):
        header = tk.Frame(self.root, bg=self.NAVY, padx=26, pady=17)
        header.pack(fill="x")
        row = tk.Frame(header, bg=self.NAVY)
        row.pack(fill="x")
        tk.Label(row, text="BANKER'S ALGORITHM", bg=self.NAVY, fg=self.WHITE, font=("Segoe UI", 21, "bold")).pack(side="left")
        tk.Label(row, text="PT 101  /  PLATFORM TECHNOLOGIES", bg=self.NAVY, fg="#b5cbd4", font=("Segoe UI", 10, "bold")).pack(side="right", pady=8)
        tk.Label(header, text="DEADLOCK AVOIDANCE  •  SAFETY ALGORITHM SIMULATOR", bg=self.NAVY, fg="#c5d8df", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

    def _build_notebook(self):
        outer = ttk.Frame(self.root, style="App.TFrame", padding=14)
        outer.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)

        self.input_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=16)
        self.need_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=16)
        self.available_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=16)
        self.check_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=16)
        self.summary_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=16)

        self.notebook.add(self.input_tab, text="1  PROBLEM SETUP")
        self.notebook.add(self.need_tab, text="2  NEED CALCULATION")
        self.notebook.add(self.available_tab, text="3  AVAILABLE RESOURCES")
        self.notebook.add(self.check_tab, text="4  SAFETY CHECK")
        self.notebook.add(self.summary_tab, text="5  SAFETY SUMMARY")

        self._build_input_tab()
        self._build_need_tab()
        self._build_available_tab()
        self._build_check_tab()
        self._build_summary_tab()

    @staticmethod
    def _resource_names(count):
        return list("ABCDEF")[:count]

    @staticmethod
    def _vector(values):
        return "(" + ", ".join(str(v) for v in values) + ")"

    def _section_title(self, parent, title, subtitle=None):
        ttk.Label(parent, text=title, font=("Segoe UI", 16, "bold"), foreground=self.NAVY).pack(anchor="w")
        if subtitle:
            ttk.Label(parent, text=subtitle, style="Muted.TLabel", wraplength=1200, justify="left").pack(anchor="w", pady=(5, 14))

    @staticmethod
    def _scroll_widget(event, widget):
        delta = int(-event.delta / 120) if event.delta else 0
        if delta:
            widget.yview_scroll(delta, "units")
        return "break"

    @staticmethod
    def _scroll_widget_linux(event, widget):
        widget.yview_scroll(-1 if event.num == 4 else 1, "units")
        return "break"

    def _on_need_mousewheel(self, event):
        delta = int(-event.delta / 120) if event.delta else 0
        if delta:
            self.need_canvas.yview_scroll(delta, "units")
        return "break"

    def _on_need_mousewheel_linux(self, event):
        self.need_canvas.yview_scroll(-1 if event.num == 4 else 1, "units")
        return "break"

    def _make_scrolled_text(self, parent, height=12):
        frame = ttk.Frame(parent, style="Card.TFrame")
        text = tk.Text(frame, height=height, wrap="word", relief="flat", bg=self.PANEL, fg=self.TEXT, font=("Segoe UI", 11), padx=14, pady=12, spacing1=3, spacing3=3)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=ybar.set)
        text.pack(side="left", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        text.configure(state="disabled")
        text.bind("<MouseWheel>", lambda event, widget=text: self._scroll_widget(event, widget))
        text.bind("<Button-4>", lambda event, widget=text: self._scroll_widget_linux(event, widget))
        text.bind("<Button-5>", lambda event, widget=text: self._scroll_widget_linux(event, widget))
        return frame, text

    def _set_text(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _make_tree(self, parent, columns, headings, widths=None, height=12):
        frame = ttk.Frame(parent, style="Card.TFrame")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height, selectmode="browse")
        widths = widths or {}
        for col in columns:
            tree.heading(col, text=headings[col])
            tree.column(col, width=widths.get(col, 140), minwidth=85, anchor="center", stretch=True)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        tree.bind("<MouseWheel>", lambda event, widget=tree: self._scroll_widget(event, widget))
        tree.bind("<Button-4>", lambda event, widget=tree: self._scroll_widget_linux(event, widget))
        tree.bind("<Button-5>", lambda event, widget=tree: self._scroll_widget_linux(event, widget))
        return frame, tree

    # ------------------------------------------------------------------
    # 	TAB 1 - PROBLEM SETUP
    # ------------------------------------------------------------------

    def _build_input_tab(self):
        self._section_title(self.input_tab, "PROBLEM SETUP", "Enter the system dimensions, Total Resources, Allocation Matrix, and Max Matrix. All fields must be completed before computing.")

        self.input_canvas = tk.Canvas(self.input_tab, bg=self.WHITE, highlightthickness=0)
        self.input_scrollbar = ttk.Scrollbar(self.input_tab, orient="vertical", command=self.input_canvas.yview)
        self.input_inner = ttk.Frame(self.input_canvas, style="Card.TFrame")
        self.input_inner.bind("<Configure>", lambda _e: self.input_canvas.configure(scrollregion=self.input_canvas.bbox("all")))
        self.input_window = self.input_canvas.create_window((0, 0), window=self.input_inner, anchor="nw")
        self.input_canvas.configure(yscrollcommand=self.input_scrollbar.set)
        self.input_canvas.pack(side="left", fill="both", expand=True)
        self.input_scrollbar.pack(side="right", fill="y")
        self.input_canvas.bind("<Configure>", lambda e: self.input_canvas.itemconfigure(self.input_window, width=e.width))
        self.input_canvas.bind("<Enter>", self._bind_input_mousewheel)
        self.input_canvas.bind("<Leave>", self._unbind_input_mousewheel)

    def _build_configuration_controls(self):
        config = ttk.LabelFrame(self.input_inner, text="SYSTEM DIMENSIONS", style="Section.TLabelframe")
        config.pack(fill="x", pady=(0, 12))
        ttk.Label(config, text="Number of Processes:").grid(row=0, column=0, sticky="w", padx=5, pady=6)
        process_spin = ttk.Spinbox(config, from_=1, to=self.MAX_PROCESSES, width=9, textvariable=self.process_count_var)
        process_spin.grid(row=0, column=1, padx=5, pady=6)
        process_spin.bind("<KeyRelease>", self._on_dimensions_edited)
        process_spin.bind("<<Increment>>", self._on_dimensions_edited)
        ttk.Label(config, text="Resource Types:").grid(row=0, column=2, sticky="w", padx=(22, 5), pady=6)
        resource_spin = ttk.Spinbox(config, from_=1, to=self.MAX_RESOURCES, width=9, textvariable=self.resource_count_var)
        resource_spin.grid(row=0, column=3, padx=5, pady=6)
        resource_spin.bind("<KeyRelease>", self._on_dimensions_edited)
        resource_spin.bind("<<Increment>>", self._on_dimensions_edited)
        ttk.Button(config, text="GENERATE / UPDATE TABLES", style="Secondary.TButton", command=self.generate_input_tables).grid(row=0, column=4, padx=(22, 5), pady=6)

    def _capture_current_values(self):
        return (
            [e.get().strip() for e in self.total_entries],
            [[e.get().strip() for e in row] for row in self.allocation_entries],
            [[e.get().strip() for e in row] for row in self.max_entries],
        )

    def _make_entry(self, parent, row, col, value="", width=9):
        entry = ttk.Entry(parent, width=width, justify="center", font=("Segoe UI", 11))
        entry.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
        if value != "":
            entry.insert(0, str(value))
        entry.bind("<KeyRelease>", self._on_input_edited)
        entry.bind("<<Paste>>", self._on_input_edited)
        return entry

    def _on_input_edited(self, _event=None):
        if not self._updating_fields:
            self.clear_results("INPUT CHANGED  |  Select COMPUTE to refresh all calculations.")

    def _on_dimensions_edited(self, _event=None):
        if not self._updating_fields:
            self.clear_results("DIMENSIONS CHANGED  |  Select GENERATE / UPDATE TABLES, then COMPUTE.")

    def generate_input_tables(self, initial=False):
        if initial:
            old_total, old_allocation, old_maximum = [], [], []
        else:
            old_total, old_allocation, old_maximum = self._capture_current_values()

        try:
            process_count = int(self.process_count_var.get().strip())
            resource_count = int(self.resource_count_var.get().strip())
            if not 1 <= process_count <= self.MAX_PROCESSES:
                raise ValueError
            if not 1 <= resource_count <= self.MAX_RESOURCES:
                raise ValueError
        except (ValueError, AttributeError):
            messagebox.showerror("Invalid Dimensions", f"Choose 1–{self.MAX_PROCESSES} processes and 1–{self.MAX_RESOURCES} resource types.", parent=self.root)
            return

        self._updating_fields = True
        try:
            for widget in self.input_inner.winfo_children():
                widget.destroy()
            self.total_entries, self.allocation_entries, self.max_entries = [], [], []
            self._build_configuration_controls()
            resources = self._resource_names(resource_count)

            total_box = ttk.LabelFrame(self.input_inner, text="TOTAL RESOURCES", style="Section.TLabelframe")
            total_box.pack(fill="x", pady=(0, 12))
            for r, name in enumerate(resources):
                ttk.Label(total_box, text=name, font=("Segoe UI", 10, "bold")).grid(row=0, column=r, padx=5, pady=3)
                value = old_total[r] if r < len(old_total) else ""
                self.total_entries.append(self._make_entry(total_box, 1, r, value))

            self._create_matrix("ALLOCATION MATRIX", resources, process_count, old_allocation, self.allocation_entries)
            self._create_matrix("MAX MATRIX", resources, process_count, old_maximum, self.max_entries)

            buttons = ttk.Frame(self.input_inner, style="Card.TFrame")
            buttons.pack(fill="x", pady=(8, 10))
            ttk.Button(buttons, text="COMPUTE BANKER'S ALGORITHM", style="Accent.TButton", command=self.compute).pack(side="left", padx=(0, 8))
            ttk.Button(buttons, text="CLEAR INPUTS", style="Secondary.TButton", command=self.clear_inputs).pack(side="left", padx=4)
            ttk.Button(buttons, text="CLEAR RESULTS", style="Secondary.TButton", command=self.clear_results).pack(side="left", padx=4)

            ttk.Label(self.input_inner, text="INPUT RULES\n• Use nonnegative whole numbers only.\n• Allocation must not exceed Max.\n• Total Allocated must not exceed Total Resources.\n• Max claim for a resource cannot exceed that resource's total amount.", style="Muted.TLabel", justify="left").pack(anchor="w", pady=(2, 12))
            self.input_canvas.update_idletasks()
            self.input_canvas.configure(scrollregion=self.input_canvas.bbox("all"))
        finally:
            self._updating_fields = False

        if not initial:
            self.clear_results("TABLES UPDATED  |  Review the inputs, then select COMPUTE.")

    def _create_matrix(self, title, resources, process_count, old_matrix, target):
        box = ttk.LabelFrame(self.input_inner, text=title, style="Section.TLabelframe")
        box.pack(fill="x", pady=(0, 12))
        ttk.Label(box, text="Process", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=4, pady=4)
        for r, name in enumerate(resources, start=1):
            ttk.Label(box, text=name, font=("Segoe UI", 10, "bold")).grid(row=0, column=r, padx=4, pady=4)
        for p in range(process_count):
            ttk.Label(box, text=f"P{p}", font=("Segoe UI", 10, "bold")).grid(row=p + 1, column=0, padx=4, pady=4)
            row_entries = []
            for r in range(len(resources)):
                value = old_matrix[p][r] if p < len(old_matrix) and r < len(old_matrix[p]) else ""
                row_entries.append(self._make_entry(box, p + 1, r + 1, value, width=8))
            target.append(row_entries)

    def _bind_input_mousewheel(self, _event=None):
        self.root.bind_all("<MouseWheel>", self._on_input_mousewheel)
        self.root.bind_all("<Button-4>", self._on_input_mousewheel_linux)
        self.root.bind_all("<Button-5>", self._on_input_mousewheel_linux)

    def _unbind_input_mousewheel(self, _event=None):
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

    def _on_input_mousewheel(self, event):
        self.input_canvas.yview_scroll(int(-event.delta / 120), "units")
        return "break"

    def _on_input_mousewheel_linux(self, event):
        self.input_canvas.yview_scroll(-1 if event.num == 4 else 1, "units")
        return "break"

    def clear_inputs(self):
        self._updating_fields = True
        try:
            for entry in self.total_entries:
                entry.delete(0, "end")
            for matrix in (self.allocation_entries, self.max_entries):
                for row in matrix:
                    for entry in row:
                        entry.delete(0, "end")
        finally:
            self._updating_fields = False
        self.clear_results("INPUTS CLEARED  |  Enter a new problem to continue.")

    # ------------------------------------------------------------------
    # TAB 2 - NEED CALCULATION
    # ------------------------------------------------------------------

    def _build_need_tab(self):
        self._section_title(self.need_tab, "NEED MATRIX CALCULATION", "The remaining resource requirement of each process is calculated using Need = Max − Allocation.")

        self.need_scroll_frame = ttk.Frame(self.need_tab, style="Card.TFrame")
        self.need_scroll_frame.pack(fill="both", expand=True)
        self.need_canvas = tk.Canvas(self.need_scroll_frame, bg=self.WHITE, highlightthickness=0)
        self.need_scrollbar = ttk.Scrollbar(self.need_scroll_frame, orient="vertical", command=self.need_canvas.yview)
        self.need_content = ttk.Frame(self.need_canvas, style="Card.TFrame")
        self.need_content_window = self.need_canvas.create_window((0, 0), window=self.need_content, anchor="nw")
        self.need_canvas.configure(yscrollcommand=self.need_scrollbar.set)
        self.need_canvas.pack(side="left", fill="both", expand=True)
        self.need_scrollbar.pack(side="right", fill="y")
        self.need_content.bind("<Configure>", lambda _e: self.need_canvas.configure(scrollregion=self.need_canvas.bbox("all")))
        self.need_canvas.bind("<Configure>", lambda e: self.need_canvas.itemconfigure(self.need_content_window, width=e.width))

        formula = tk.Label(self.need_content, text="NEED = MAX − ALLOCATION", bg=self.NAVY_LIGHT, fg=self.WHITE, font=("Segoe UI", 14, "bold"), padx=16, pady=13, anchor="w")
        formula.pack(fill="x", pady=(0, 12))

        detail_frame = ttk.Frame(self.need_content, style="Card.TFrame")
        detail_frame.pack(fill="x", pady=(0, 12))
        self.need_detail_text = tk.Text(detail_frame, height=self.MAX_PROCESSES + 4, wrap="word", relief="flat", bg=self.PANEL, fg=self.TEXT, font=("Segoe UI", 12), padx=14, pady=12, spacing1=4, spacing3=4, borderwidth=0)
        self.need_detail_text.pack(fill="x", expand=True)
        self.need_detail_text.configure(state="disabled")

        ttk.Label(self.need_content, text="RESULTING NEED MATRIX", font=("Segoe UI", 12, "bold"), foreground=self.NAVY).pack(anchor="w", pady=(0, 7))

        self.need_tree_frame = ttk.Frame(self.need_content, style="Card.TFrame")
        self.need_tree = ttk.Treeview(self.need_tree_frame, columns=("process", "A"), show="headings", height=self.MAX_PROCESSES, selectmode="browse")
        self.need_tree.heading("process", text="PROCESS")
        self.need_tree.heading("A", text="A")
        self.need_tree.column("process", width=110, minwidth=90, anchor="center", stretch=False)
        self.need_tree.column("A", width=110, minwidth=85, anchor="center", stretch=True)
        need_xbar = ttk.Scrollbar(self.need_tree_frame, orient="horizontal", command=self.need_tree.xview)
        self.need_tree.configure(xscrollcommand=need_xbar.set)
        self.need_tree.grid(row=0, column=0, sticky="nsew")
        need_xbar.grid(row=1, column=0, sticky="ew")
        self.need_tree_frame.rowconfigure(0, weight=1)
        self.need_tree_frame.columnconfigure(0, weight=1)
        self.need_tree_frame.pack(fill="x", expand=False, pady=(0, 12))

        for widget in (self.need_canvas, self.need_content, formula, detail_frame, self.need_detail_text, self.need_tree_frame, self.need_tree):
            widget.bind("<MouseWheel>", self._on_need_mousewheel, add="+")
            widget.bind("<Button-4>", self._on_need_mousewheel_linux, add="+")
            widget.bind("<Button-5>", self._on_need_mousewheel_linux, add="+")

    # ------------------------------------------------------------------
    # TAB 3 - AVAILABLE RESOURCES
    # ------------------------------------------------------------------

    def _build_available_tab(self):
        self._section_title(self.available_tab, "AVAILABLE RESOURCES CALCULATION", "Available resources are the total resources that have not been allocated to any process.")
        formula = tk.Label(self.available_tab, text="TOTAL ALLOCATED = SUM OF ALLOCATION COLUMNS     |     AVAILABLE = TOTAL RESOURCES − TOTAL ALLOCATED", bg=self.NAVY_LIGHT, fg=self.WHITE, font=("Segoe UI", 11, "bold"), padx=14, pady=12, anchor="w", wraplength=1200, justify="left")
        formula.pack(fill="x", pady=(0, 12))
        self.available_detail_frame, self.available_detail_text = self._make_scrolled_text(self.available_tab, height=16)
        self.available_detail_frame.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # TAB 4 - SAFETY CHECK
    # ------------------------------------------------------------------

    def _build_check_tab(self):
        self._section_title(self.check_tab, "SAFETY CHECK / PROCESS EVALUATION", "Each comparison is taken directly from the Safety Algorithm. After a process passes, its Allocation is returned to Work and the scan restarts from P0.")
        formula = tk.Label(self.check_tab, text="NEED ≤ WORK", bg=self.NAVY_LIGHT, fg=self.WHITE, font=("Segoe UI", 13, "bold"), padx=14, pady=12, anchor="w")
        formula.pack(fill="x", pady=(0, 12))

        columns = ("step", "process", "need", "work", "result", "work_update", "work_after")

        headings = {
            "step": "STEP",
            "process": "PROCESS CHECKED",
            "need": "NEED",
            "work": "WORK BEFORE",
            "result": "RESULT",
            "work_update": "WORK UPDATE (WORK + ALLOCATION)",
            "work_after": "WORK AFTER FINISH",
        }

        widths = {
            "step": 75,
            "process": 130,
            "need": 150,
            "work": 150,
            "result": 120,
            "work_update": 280,
            "work_after": 175,
        }

        self.check_tree_frame, self.check_tree = self._make_tree(
            self.check_tab,
            columns,
            headings,
            widths,
            height=14
        )

        self.check_tree_frame.pack(fill="both", expand=True)
        self.check_tree.tag_configure("pass", background=self.GREEN_BG, foreground=self.GREEN_FG)
        self.check_tree.tag_configure("wait", background="#f3f6f7", foreground=self.TEXT)

        self.check_note = tk.Label(
            self.check_tab,
            text="No safety evaluation has been run yet.",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 10),
            padx=12,
            pady=10,
            anchor="w",
            justify="left",
            wraplength=1200
        )
        self.check_note.pack(fill="x", pady=(10, 0))

    # ------------------------------------------------------------------
    # TAB 5 - SAFETY COMPUTATION SUMMARY
    # ------------------------------------------------------------------

    def _build_summary_tab(self):
        self._section_title(
            self.summary_tab,
            "SAFETY COMPUTATION SUMMARY",
            "The table follows the professor's reference format and records the Initial Work plus every process that successfully finishes.",
        )

        self.summary_scroll_frame = ttk.Frame(self.summary_tab, style="Card.TFrame")
        self.summary_scroll_frame.pack(fill="both", expand=True)

        self.summary_canvas = tk.Canvas(
            self.summary_scroll_frame,
            bg=self.WHITE,
            highlightthickness=0,
            yscrollincrement=24,
        )
        self.summary_scrollbar = ttk.Scrollbar(
            self.summary_scroll_frame,
            orient="vertical",
            command=self.summary_canvas.yview,
        )
        self.summary_content = ttk.Frame(self.summary_canvas, style="Card.TFrame")
        self.summary_content_window = self.summary_canvas.create_window(
            (0, 0), window=self.summary_content, anchor="nw"
        )
        self.summary_canvas.configure(yscrollcommand=self.summary_scrollbar.set)
        self.summary_canvas.pack(side="left", fill="both", expand=True)
        self.summary_scrollbar.pack(side="right", fill="y")

        self.summary_content.bind(
            "<Configure>",
            lambda _event: self.summary_canvas.configure(
                scrollregion=self.summary_canvas.bbox("all")
            ),
        )
        self.summary_canvas.bind(
            "<Configure>",
            lambda event: self.summary_canvas.itemconfigure(
                self.summary_content_window, width=event.width
            ),
        )

        self.summary_canvas.bind("<Enter>", self._bind_summary_mousewheel)
        self.summary_canvas.bind("<Leave>", self._unbind_summary_mousewheel)

        result_panel = ttk.Frame(self.summary_content, style="Card.TFrame")
        result_panel.pack(fill="x", pady=(0, 12))

        self.final_status = tk.Label(
            result_panel,
            text="FINAL SYSTEM STATUS: AWAITING INPUT",
            bg="#e8eef1",
            fg=self.MUTED,
            font=("Segoe UI", 17, "bold"),
            padx=16,
            pady=15,
            anchor="w",
        )
        self.final_status.pack(fill="x", pady=(0, 9))

        self.sequence_heading = ttk.Label(
            result_panel,
            text="SAFE SEQUENCE",
            font=("Segoe UI", 13, "bold"),
            foreground=self.NAVY,
        )
        self.sequence_heading.pack(anchor="w", pady=(2, 6))

        self.final_sequence = tk.Label(
            result_panel,
            text="Safe Sequence: Awaiting computation",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 14, "bold"),
            padx=16,
            pady=14,
            anchor="w",
            justify="left",
            wraplength=1200,
        )
        self.final_sequence.pack(fill="x")

        self.finish_flags_label = ttk.Label(
            result_panel,
            text="Finish Flags: —",
            style="Muted.TLabel",
        )
        self.finish_flags_label.pack(anchor="w", pady=(8, 0))

        ttk.Label(
            self.summary_content,
            text="ITERATION / WORK SUMMARY",
            font=("Segoe UI", 12, "bold"),
            foreground=self.NAVY,
        ).pack(anchor="w", pady=(2, 6))

        columns = ("iteration", "before", "process", "released", "after")
        headings = {
            "iteration": "ITERATION",
            "before": "WORK BEFORE",
            "process": "PROCESS SELECTED",
            "released": "ALLOCATION RELEASED",
            "after": "WORK AFTER",
        }
        widths = {
            "iteration": 115,
            "before": 190,
            "process": 210,
            "released": 220,
            "after": 190,
        }
        self.summary_tree_frame = ttk.Frame(self.summary_content, style="Card.TFrame")
        self.summary_tree_frame.pack(fill="x", expand=False)
        self.summary_tree = ttk.Treeview(
            self.summary_tree_frame,
            columns=columns,
            show="headings",
            height=MAX_SUMMARY_ROWS,
            selectmode="browse",
        )
        for col in columns:
            self.summary_tree.heading(col, text=headings[col])
            self.summary_tree.column(
                col,
                width=widths[col],
                minwidth=85,
                anchor="center",
                stretch=True,
            )
        summary_xbar = ttk.Scrollbar(
            self.summary_tree_frame,
            orient="horizontal",
            command=self.summary_tree.xview,
        )
        self.summary_tree.configure(xscrollcommand=summary_xbar.set)
        self.summary_tree.grid(row=0, column=0, sticky="ew")
        summary_xbar.grid(row=1, column=0, sticky="ew")
        self.summary_tree_frame.columnconfigure(0, weight=1)

        self.summary_tree.tag_configure("initial", background="#edf4f6")
        self.summary_tree.tag_configure("step", background=self.WHITE)

    def _bind_summary_mousewheel(self, _event=None):
        self.root.bind_all("<MouseWheel>", self._on_summary_mousewheel)
        self.root.bind_all("<Button-4>", self._on_summary_mousewheel_linux)
        self.root.bind_all("<Button-5>", self._on_summary_mousewheel_linux)

    def _unbind_summary_mousewheel(self, _event=None):
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

    def _on_summary_mousewheel(self, event):
        delta = int(-event.delta / 120) if event.delta else 0
        if delta:
            self.summary_canvas.yview_scroll(delta, "units")
        return "break"

    def _on_summary_mousewheel_linux(self, event):
        self.summary_canvas.yview_scroll(-1 if event.num == 4 else 1, "units")
        return "break"

    # ------------------------------------------------------------------
    # INPUT VALIDATION AND COMPUTATION
    # ------------------------------------------------------------------

    def _read_inputs(self):
        def read_entry(entry, label):
            raw = entry.get().strip()
            if not raw:
                raise ValueError(f"{label} is blank. Fill in every input field.")
            try:
                value = int(raw)
            except ValueError:
                raise ValueError(f"{label} must be a whole number. Received: {raw!r}")
            if value < 0:
                raise ValueError(f"{label} cannot be negative.")
            return value

        try:
            requested_processes = int(self.process_count_var.get().strip())
            requested_resources = int(self.resource_count_var.get().strip())
        except (ValueError, AttributeError):
            raise ValueError("Enter valid system dimensions and select GENERATE / UPDATE TABLES.")
        if requested_processes != len(self.allocation_entries) or requested_resources != len(self.total_entries):
            raise ValueError("The system dimensions were changed. Select GENERATE / UPDATE TABLES before computing.")

        resources = self._resource_names(len(self.total_entries))
        total = [read_entry(entry, f"Total Resources {resources[r]}") for r, entry in enumerate(self.total_entries)]
        allocation = [[read_entry(entry, f"Allocation P{p}, resource {resources[r]}") for r, entry in enumerate(row)] for p, row in enumerate(self.allocation_entries)]
        maximum = [[read_entry(entry, f"Max P{p}, resource {resources[r]}") for r, entry in enumerate(row)] for p, row in enumerate(self.max_entries)]
        validate_input_data(total, allocation, maximum)
        return {"total": total, "allocation": allocation, "maximum": maximum, "resources": resources}

    def compute(self):
        self.clear_results("COMPUTING  |  Validating current input values...")
        try:
            data = self._read_inputs()
            total_allocated, available, need = compute_resource_values(data["total"], data["allocation"], data["maximum"])
            safety = run_safety_algorithm(data["allocation"], need, available)
            snapshot = {
                "data": data,
                "total_allocated": total_allocated,
                "available": available,
                "need": need,
                "safety": safety,
            }
            self.display_results(snapshot)
            self._has_current_result = True
            self.notebook.select(self.need_tab)
        except ValueError as error:
            self.clear_results("INVALID INPUT  |  Correct the input problem and compute again.")
            messagebox.showerror("Input Error", str(error), parent=self.root)
        except Exception as error:
            self.clear_results("COMPUTATION ERROR  |  No previous result is being displayed.")
            messagebox.showerror("Unexpected Error", f"The computation could not be completed:\n{error}", parent=self.root)

    # ------------------------------------------------------------------
    # DISPLAY COMPUTATION RESULTS
    # ------------------------------------------------------------------

    def _populate_matrix_tree(self, tree, matrix, resources):
        tree.delete(*tree.get_children())
        columns = ("process",) + tuple(resources)
        tree.configure(columns=columns)
        tree.heading("process", text="PROCESS")
        tree.column("process", width=100, minwidth=85, anchor="center", stretch=False)
        for name in resources:
            tree.heading(name, text=name)
            tree.column(name, width=110, minwidth=75, anchor="center", stretch=True)
        for p, row in enumerate(matrix):
            tree.insert("", "end", values=(f"P{p}", *row))

    def display_results(self, snapshot):
        data = snapshot["data"]
        total_allocated = snapshot["total_allocated"]
        available = snapshot["available"]
        need = snapshot["need"]
        safety = snapshot["safety"]
        resources = data["resources"]

        need_lines = ["Formula: Need = Max − Allocation", ""]
        for p in range(len(data["allocation"])):
            need_lines.append(
                f"P{p}: {self._vector(data['maximum'][p])} − {self._vector(data['allocation'][p])} = {self._vector(need[p])}"
            )
        self._set_text(self.need_detail_text, "\n".join(need_lines))
        self._populate_matrix_tree(self.need_tree, need, resources)
        self.need_canvas.update_idletasks()
        self.need_canvas.configure(scrollregion=self.need_canvas.bbox("all"))

        available_lines = [
            "Formula: Total Allocated = Sum of Allocation Columns",
            "Formula: Available = Total Resources − Total Allocated",
            "",
        ]
        for r, name in enumerate(resources):
            terms = " + ".join(str(data["allocation"][p][r]) for p in range(len(data["allocation"])))
            available_lines.append(f"Resource {name}: {terms} = {total_allocated[r]}")
        available_lines.extend([
            "",
            f"Total Resources  = {self._vector(data['total'])}",
            f"Total Allocated  = {self._vector(total_allocated)}",
            f"Available = Total − Total Allocated = {self._vector(data['total'])} − {self._vector(total_allocated)} = {self._vector(available)}",
            "",
            "Initial Work = Available",
            f"Work = {self._vector(available)}",
        ])
        self._set_text(self.available_detail_text, "\n".join(available_lines))

        self.check_tree.delete(*self.check_tree.get_children())

        for check in safety["checks"]:
            if check["passed"]:
                result = "TRUE — FINISH"

                work_update = (
                    f"{self._vector(check['work'])} + "
                    f"{self._vector(check['allocation'])}"
                )

                after = self._vector(check["work_after"])
                tag = "pass"

            else:
                result = "FALSE — WAIT"
                work_update = "Not updated"
                after = "Not updated"
                tag = "wait"

            self.check_tree.insert(
                "",
                "end",
                values=(
                    check["step"],
                    check["process"],
                    self._vector(check["need"]),
                    self._vector(check["work"]),
                    result,
                    work_update,
                    after,
                ),
                tags=(tag,),
            )

        if safety["safe"]:
            self.check_note.configure(
                text="Every process passed Need ≤ Work at its turn. Its Allocation was returned to Work, and the algorithm restarted the scan from P0.",
                bg=self.GREEN_BG,
                fg=self.GREEN_FG,
            )
        else:
            completed = ", ".join(safety["sequence"]) or "None"
            blocked = ", ".join(safety["unfinished"])

            self.check_note.configure(
                text=f"The final complete scan found no eligible unfinished process. Completed: {completed}. Still unfinished: {blocked}. Work remained {self._vector(safety['final_work'])}.",
                bg=self.RED_BG,
                fg=self.RED_FG,
            )

        self.summary_tree.delete(*self.summary_tree.get_children())
        self.summary_tree.configure(height=max(1, len(safety["trace"])))
        for item in safety["trace"]:
            before = self._vector(item["work_before"])
            released = item["released"] if isinstance(item["released"], str) else self._vector(item["released"])
            after = self._vector(item["work_after"])
            tag = "initial" if item["iteration"] == "Initial" else "step"
            self.summary_tree.insert(
                "", "end",
                values=(item["iteration"], before, item["process"], released, after),
                tags=(tag,),
            )

        self.finish_flags_label.configure(text=f"Initial Finish Flags: {[False] * len(safety['finish'])}     |     Final Finish Flags: {safety['finish']}")
        if safety["safe"]:
            sequence = " → ".join(safety["sequence"])
            self.final_status.configure(text="FINAL SYSTEM STATUS: SAFE STATE", bg=self.GREEN_BG, fg=self.GREEN_FG)
            self.final_sequence.configure(text=f"SAFE SEQUENCE:  {sequence}\nFinal Work = {self._vector(safety['final_work'])}", bg=self.GREEN_BG, fg=self.GREEN_FG)
        else:
            completed = ", ".join(safety["sequence"]) or "None"
            unfinished = ", ".join(safety["unfinished"])
            self.final_status.configure(text="FINAL SYSTEM STATUS: UNSAFE STATE", bg=self.RED_BG, fg=self.RED_FG)
            self.final_sequence.configure(text=f"SAFE SEQUENCE:  NONE — NO COMPLETE SAFE SEQUENCE EXISTS\nProcesses completed before stopping: {completed}\nStill unfinished: {unfinished}\nWork when stopped = {self._vector(safety['final_work'])}", bg=self.RED_BG, fg=self.RED_FG)

        self.summary_content.update_idletasks()
        self.summary_canvas.configure(scrollregion=self.summary_canvas.bbox("all"))

    # ------------------------------------------------------------------
    # CLEAR COMPUTATION RESULTS
    # ------------------------------------------------------------------

    def clear_results(self, message="AWAITING INPUT"):
        self._has_current_result = False
        if hasattr(self, "need_tree"):
            self.need_tree.delete(*self.need_tree.get_children())
            self.need_canvas.update_idletasks()
            self.need_canvas.configure(scrollregion=self.need_canvas.bbox("all"))
            self.check_tree.delete(*self.check_tree.get_children())
            self.summary_tree.delete(*self.summary_tree.get_children())
            self._set_text(self.need_detail_text, "No current calculation. Enter valid inputs and select COMPUTE.")
            self._set_text(self.available_detail_text, "No current calculation. Enter valid inputs and select COMPUTE.")
            self.check_note.configure(text="No safety evaluation has been run yet.", bg=self.PANEL, fg=self.MUTED)
            self.final_status.configure(text=f"FINAL SYSTEM STATUS: {message}", bg="#e8eef1", fg=self.MUTED)
            self.final_sequence.configure(text="SAFE SEQUENCE: Awaiting computation", bg=self.PANEL, fg=self.TEXT)
            self.finish_flags_label.configure(text="Finish Flags: —")
            self.summary_tree.configure(height=MAX_SUMMARY_ROWS)
            self.summary_content.update_idletasks()
            self.summary_canvas.configure(scrollregion=self.summary_canvas.bbox("all"))
            self.summary_canvas.yview_moveto(0)


# =============================================================================
# 3. APPLICATION ENTRY POINT
# =============================================================================


def main():
    root = tk.Tk()
    BankersAlgorithmSimulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()