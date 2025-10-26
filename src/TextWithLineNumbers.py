from tkinter import *


class CustomText(Text):
    def __init__(self, *args, **kwargs):
        Text.__init__(self, *args, **kwargs)

        # create a proxy for the underlying widget
        self._orig = self._w + "_orig"
        self.tk.call("rename", self._w, self._orig)
        self.tk.createcommand(self._w, self._proxy)

    def _proxy(self, *args):
        # let the actual widget perform the requested action
        cmd = (self._orig,) + args
        result = self.tk.call(cmd)

        # generate an event if something was added or deleted,
        # or the cursor position changed
        if (args[0] in ("insert", "replace", "delete") or
                args[0:3] == ("mark", "set", "insert") or
                args[0:2] == ("xview", "moveto") or
                args[0:2] == ("xview", "scroll") or
                args[0:2] == ("yview", "moveto") or
                args[0:2] == ("yview", "scroll")
            ):
            self.event_generate("<<Change>>", when="tail")

        # return what the actual widget returned
        return result


class TextLineNumbers(Canvas):
    def __init__(self, *args, **kwargs):
        Canvas.__init__(self, *args, **kwargs)
        self.textwidget = None

    def attach(self, text_widget):
        self.textwidget = text_widget

    def redraw(self, *args):
        '''redraw line numbers'''
        self.delete("all")

        i = self.textwidget.index("@0,0")
        while True:
            dline = self.textwidget.dlineinfo(i)
            if dline is None:
                break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.create_text(2, y, anchor="nw", text=linenum)
            i = self.textwidget.index("%s+1line" % i)


class TextWithLineNumbers(Frame):
    def __init__(self, *args, **kwargs):
        Frame.__init__(self, *args, **kwargs)
        self.text = CustomText(self, font=("Courirer", 10),
                               wrap="none", fg="#33312F", bg="#F9F7F7")
        self.vsb = Scrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=self.vsb.set)
        self.text.tag_configure("bigfont", font=("Helvetica", "24", "bold"))
        self.text.tag_config(
            'highlight', background='#C3DEFE', foreground='black')
        self.text.tag_config(
            'lookup', background='#EA4F80', foreground='white')
        self.linenumbers = TextLineNumbers(self, width=30)
        self.linenumbers.attach(self.text)
        self.vsb.pack(side="right", fill="y")
        self.linenumbers.pack(side="left", fill="y")
        self.text.pack(side="right", fill="both", expand=True)

        self.text.bind("<<Change>>", self._on_change)
        self.text.bind("<Configure>", self._on_change)

    def _on_change(self, event):
        self.linenumbers.redraw()

    def insert(self, text):
        self.text.config(state=NORMAL)
        self.text.insert(END, text)
        self.text.config(state=DISABLED)

    def delete(self):
        self.text.config(state=NORMAL)
        self.text.delete('1.0', END)
        self.text.config(state=DISABLED)

    def tag_config(self, *args):
        self.text.tag_config(*args)

    def tag_add(self, *args):
        self.text.tag_add(*args)

    def tag_remove(self, *args):
        self.text.tag_remove(*args)

    def search(self, *args):
        self.text.search(*args)

    def remove_all_tags(self):
        for tag in self.text.tag_names():
            self.text.tag_remove(tag, "1.0", "end")

    def see(self, lineNumber, endLine=None):
        self.remove_all_tags()
        lineNumber = str(lineNumber)
        col = None
        row = lineNumber
        if lineNumber.find(".") != -1:
            row, col = lineNumber.split('.')

        if col == None:
            pos = row+".0"
        else:
            pos = lineNumber

        if endLine == None:
            endLine = row+".1000"

        self.text.see(pos)
        self.text.tag_add("highlight", pos, endLine)
        # self.text.focus_set()
        self.linenumbers.redraw()

    def highlight_rows(self, lineNumbers, remove_tags=False, tag_name="highlight"):
        if remove_tags:
            self.text.tag_remove(tag_name, "1.0", "end")

        for line in lineNumbers:
            start = str(line) + '.0'
            end = str(line) + '.1000'
            self.text.tag_add(tag_name, start, end)
