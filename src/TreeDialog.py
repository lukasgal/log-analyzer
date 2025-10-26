import tkinter as tk
from tkinter import ttk
from CustomTreeView import CustomTreeView

class TreeDialog(tk.Toplevel):
    
    def __init__(self, parent, title, copy_from_treeview, scroll_to_line_callback, data, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.title(title)
        self.wm_state('zoomed') 
        
        wdTree = CustomTreeView(self, scroll_to_line_callback, None, copy_from_treeview, True)

    
        if data == None:
            data = []
    

        for templRow in data:
            wdTree.insert('', 'end', text=templRow["dateTime"], values=(templRow["dateTime"], str(templRow["logType"]), str(
                    templRow["className"]), str(templRow["threadName"]), str(templRow["description"]), str(templRow["startLine"]), str(templRow["endLine"])))
	
        wdTree.pack(expand=True, fill=tk.BOTH, padx=0, pady=10)

    def show(self):
        self.deiconify() 
