import tkinter as tk
from tkinter import ttk, NO

class CustomTreeView(ttk.Frame):
    def __init__(self, parent, scroll_to_line_callback, drop_callback, copy_callback, is_thread_dump:bool = False, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.is_thread_dump = is_thread_dump
        self.tree = ttk.Treeview(self, selectmode='extended', height=800, takefocus=True)
        self.tree.auto_size_columns = False
        self.tree["columns"] = ("#0", "logType", "className", "threadName", "description")

        self._setup_columns()
        self._setup_bindings(scroll_to_line_callback, drop_callback, copy_callback)
        self._setup_tags()
        self._add_scrollbar()

        self.tree.pack(expand=True, fill=tk.BOTH)

    def _setup_columns(self):
        self.tree.heading("#0", text="TIMESTAMP")
        self.tree.column("#0", width=200, stretch=NO)

        self.tree.heading("logType", text="TYPE")
        self.tree.column("logType", width=100, stretch=NO)
        
        if self.is_thread_dump == True:    
            self.tree.heading("className", text="ID")
            self.tree.column("className", width=200, stretch=NO)
        else:
            self.tree.heading("className", text="CLASS")
            self.tree.column("className", width=300, stretch=NO)
            
        self.tree.heading("threadName", text="THREAD")
        self.tree.column("threadName", width=250, stretch=NO)

        self.tree.heading("description", text="DESCRIPTION")
        self.tree.column("description")

        if self.is_thread_dump == True:
            self.tree["displaycolumns"] = ("logType", "className", "description")
        else:
            self.tree["displaycolumns"] = ("logType", "className", "threadName", "description")

    def _setup_bindings(self, scroll_cb, drop_cb, copy_cb):
        self.tree.bind("<Double-1>", lambda e: scroll_cb(self.tree, e))
        self.tree.bind("<Return>", lambda e: scroll_cb(self.tree, e))
        self.tree.bind("<Control-Key-c>", lambda e: copy_cb(self.tree, e))

        if hasattr(self.tree, "register_drop_target"):  # Safety check
            self.tree.register_drop_target("*")
        self.tree.bind("<<Drop>>", drop_cb)

    def _setup_tags(self):
        severity_colors = {
            "FATAL": ['#171616', '#2e2d2d', '#595959', '#9e9e9e'],
            "ERROR": ['#EC0E4B', '#CE5D7C', '#DF7B7B', '#FBBABA'],
            "WARN":  ['#0B982A', '#2CCA4F', '#83D476', '#D1F0AE'],
            "INFO":  ['#0AE2DC', '#5AE9E5', '#A0F2F0', '#D6FFFE'],
            "DEBUG": ['#F0F938'] * 4,
            "TRACE": ['#c542f5'] * 4
        }

        shades = ['critical', 'danger', 'warn', 'normal']
        for level, colors in severity_colors.items():
            for shade, color in zip(shades, colors):
                self.tree.tag_configure(f'{level}_{shade}', background=color, foreground="black" if "F0F9" in color or level == "INFO" else "white")

    def _add_scrollbar(self):
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        vsb.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=vsb.set)

    def get_treeview(self):
        return self.tree

    def delete(self, *items):
        for item in items:
            self.tree.delete(item)

    def insert(self, parent, index, iid=None, **kwargs):
        return self.tree.insert(parent, index, iid=iid, **kwargs)

    def get_children(self, item=None):
        return self.tree.get_children(item)
    
    def selection(self):
        return self.tree.selection()
    
