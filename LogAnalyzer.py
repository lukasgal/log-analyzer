
from tkinter import *
from tkinterdnd2 import TkinterDnD
import tkinter as tk
import traceback
import tkinter.filedialog as tkFileDialog
import tkinter.messagebox as messageBox
from tkinter import ttk
from tkinter import simpledialog
import logging
import os
import re
import keyboard
from AbstractObserve import Observer
from Config import Config
from DateUtils import get_timestamp
from Parser import Parser
from TextWithLineNumbers import TextWithLineNumbers
from Tooltip import Tooltip
from CustomTreeView import CustomTreeView
from ThreadDump import ThreadDump
from TreeDialog import TreeDialog
from ThreadDependencyViewer import ThreadDependencyViewer
import pyperclip


# configure logging
Log_Format = "%(levelname)s %(asctime)s - %(message)s"

logging.basicConfig(filename="logfile.log",
                    filemode="a",
                    format=Log_Format,
                    level=logging.INFO)

logger = logging.getLogger(__name__)


try:
    config = Config.instance()
except Exception as e:
    messageBox.showerror(title="Error", message=e)
    logger.error("Config file doesn't exist")
    exit()
logger.info('starting...')

cfg_log_patterns = []
cfg_group_by = ["logType", "className"]


def load_patterns():
    global config, cfg_log_patterns
    try:
        cfg_log_patterns = config.get_log_regexp()
    except Exception as e:
        messageBox.showerror(title="Error", message=e)
        exit()


def load_group_by():
    global config, cfg_group_by
    group_by = config.get_group_by()
    if len(group_by) > 0:
        cfg_group_by = group_by


load_patterns()
load_group_by()


class SimpleObserver(Observer):

    def update(self, subject):
        if isinstance(subject, Parser):
            varStatus.set(subject._state)

        root.update()

    def analyzeLog(self, filenames):
        global wholeFileData, records, initStartTime, initEndTime, cfg_group_by

        root.config(cursor="watch")
        root.update()

        try:
            dtFormats = config.get_date_time_formats()
            parser = Parser(filenames=filenames, group_by=cfg_group_by,
                            dateTimeFormats=dtFormats, patterns=cfg_log_patterns)
            parser.attach(self)
            parser.parse()
            wholeFileData = parser._all_rows
            records = parser._log_rows
            initStartTime = parser._startTime
            initEndTime = parser._lastTime
            TextArea.insert(''.join(wholeFileData))
            varStatus.set("")
            varStartTime.set(initStartTime)
            varEndTime.set(initEndTime)
            root.update()
            filter()
            # inp_filter.configure(state='normal')
            inp_start_time.configure(state='normal')
            inp_end_time.configure(state='normal')

            btn_filter.configure(state='normal')
            btn_reset.configure(state='normal')

            parser.detach(self)
        except Exception as e:
            ex = traceback.format_exc()
            messageBox.showerror(title="Error", message=e)
            logger.error(ex)
            print(ex)
        finally:
            root.config(cursor="")
            varStatus.set("")


analyzer = SimpleObserver()
allThreads = ThreadDump()

def processFiles(filenames):
    global currentDir, lastSearch, searchResults, searchResultsIndex, allThreads
    allThreads.clear()
    dir = os.path.dirname(os.path.dirname(filenames[0]))
    print(dir)
    currentDir = os.path.basename(dir)
    tree.delete(*tree.get_children())
    TextArea.delete()
    lastSearch.set("")
    searchResults = []
    searchResultsIndex = 0
    analyzer.analyzeLog(filenames)


def openFile():
    global currentDir
    filenames = tkFileDialog.askopenfilenames(
        initialdir=currentDir, title="Select file", filetypes=[("all files", "*.*")])
    if(filenames):
        processFiles(filenames)


def fixed_map(option):
    return [elm for elm in style.map('Treeview', query_opt=option) if
            elm[:2] != ('!disabled', '!selected')]


def get_data_in_range(data):
    global varStartTime, varEndTime
    lookupRows = dict()
    if(len(data) > 0):
        startRange = float(get_timestamp(varStartTime.get()))
        endRange = float(get_timestamp(varEndTime.get()))
        searchValue = inp_filter.get() if inp_filter.get() else None
        searchCaseSensitive = var_search_regexp.get() == 1
        collection = []
        for row in data:
            timestampVal = float(row["timestamp"])
            typ = row["logType"]
            if timestampVal >= startRange and timestampVal <= endRange:
                if varFatal.get() != 1 and typ == "FATAL":
                    continue

                if varWarn.get() != 1 and typ == "WARN":
                    continue

                if varErr.get() != 1 and typ == "ERROR":
                    continue

                if varInfo.get() != 1 and typ == "INFO":
                    continue

                if varDebug.get() != 1 and typ == "DEBUG":
                    continue

                if varTrace.get() != 1 and typ == "TRACE":
                    continue

                if searchValue != None:
                    begin = int(row["startLine"])-1
                    end = int(row["endLine"])
                    # pickup all rows concerning the log record
                    # including log row from wholeFileData
                    content = [wholeFileData[begin]]
                    if begin != end:
                        content = wholeFileData[begin:end]

                    matches = []
                    lNo = int(row["startLine"])

                    for line in content:
                        if searchCaseSensitive:
                            if re.search(searchValue, line, re.IGNORECASE):
                                matches.append(lNo)

                        elif searchValue in line:
                            matches.append(lNo)
                        lNo += 1

                    if len(matches) == 0:
                        continue
                    else:
                        lookupRows.setdefault(row["startLine"], matches)

                collection.append(row)
        return (sorted(collection, key=lambda x: x["timestamp"]), lookupRows)
        # return collection


def set_tree_data(data, parent='', groupByThread=False, showThread=False, master_desc_key=None, showClassName=True):
    global varErr, varWarn, varInfo,watchdog_threads
    color_rows = "logType" in cfg_group_by
    use_thread_name = "threadName" in cfg_group_by
    use_class_name = "className" in cfg_group_by
    use_log_type = "logType" in cfg_group_by
    use_desc = "description" in cfg_group_by
    lookup_rows = dict()

    for (rec) in data:
        tags = ()
        filtered_data = get_data_in_range(data[rec])
        if not filtered_data:
            continue
        row = filtered_data[0]
        if(len(row) > 0):
            templRow = row[0]
            lookup_rows.update(filtered_data[1])
            no = len(row)
            typ = templRow["logType"]

            if no > 30:
                tags = (typ+"_critical")
            elif no > 20:
                tags = (typ+"_danger")
            elif no > 10:
                tags = (typ+"_warn")
            elif no > 0:
                tags = (typ+"_normal")

            threadVal = ""
            classNameVal = ""
            logTypeVal = ""

            if showThread or use_thread_name:
                threadVal = templRow["threadName"]

            if showClassName and use_class_name:
                classNameVal = templRow["className"]

            if use_log_type:
                logTypeVal = templRow["logType"]

            descVal = ""
            if use_desc:
                descVal = templRow["description"]

            if master_desc_key != None:
                descVal = templRow[master_desc_key]

            if len(row) == 1:
                tree.insert(parent, 'end', text=templRow["dateTime"], values=(templRow["dateTime"], str(templRow["logType"]), str(
                    templRow["className"]), str(templRow["threadName"]), str(templRow["description"]), str(templRow["startLine"]), str(templRow["endLine"])), tags=tags)
                continue

            group = tree.insert(parent, 'end', text="#"+str(no), values=(
                "", logTypeVal, classNameVal, threadVal, descVal), tags=(tags if color_rows else ()))

            if groupByThread:
                threads = dict()
                for r in row:
                    threads.setdefault(str(r["threadName"]), []).append(r)
                set_tree_data(threads, group, False, True)
            else:
                for (r) in row:
                    subtags = ()
                    if is_watch_dog_dump(r):
                        subtags = ("watchdog_dump")

                    if not color_rows:
                        subtags = (subtags, tags)

                    group2 = tree.insert(group, 'end', text=r["dateTime"], values=(r["dateTime"], str(r["logType"]), str(
                        r["className"]), str(r["threadName"]), str(r["description"]), str(r["startLine"]), str(r["endLine"])), tags=subtags)

                    if is_watch_dog_dump(r):
                        set_tree_data(parse_watch_dog_dump(r, allThreads),
                                      group2, False, False, "description", False)
    return lookup_rows


def is_watch_dog_dump(row):
    return row["className"].endswith(".CallWatchDog") and row["startLine"] != row["endLine"]

def parse_watch_dog_dump_other(input_string):
    pattern = re.compile("lock=([^\s]+)\s*(?:owned by ([\w-]+) Id=(\d+))?", re.IGNORECASE)
    
    match = pattern.search(input_string)
    if match:
        return {
            "lock": match.group(1),
            "thread_name": match.group(2) if match.group(2) else None,
            "thread_id": match.group(3) if match.group(3) else None
        }
    else:
        return {
            "lock": None,
            "thread_name": None,
            "thread_id": None
        }
    

        
def parse_watch_dog_dump(master_rec, collector: ThreadDump):
    pattern = re.compile(
        "^\"(?P<threadName>[^\"]+)\"\sId=(?P<id>\d+)\sin\s(?P<status>[NEW|RUNNABLE|BLOCKED|WAITING|TERMINATED|TIMED_WAITING]+)(?P<other>.*)$")
    rows = get_content_of_log_row(master_rec)
    records = dict()
    lineNo = master_rec.get("startLine")
    lastRecord = None
    lineOffset = lineNo
    for i, row in enumerate(rows):
        match = pattern.search(row)
        if match:
            if lastRecord != None:
                lastRecord["endLine"] = lineNo-1
                start = lastRecord["startLine"]-lineOffset;
                end = lastRecord["endLine"]-lineOffset
                lastRecord["details"] = rows[start:end]
            record = {}
            record["dateTime"] = master_rec.get("dateTime")
            record["logType"] = match.group("status")
            record["className"] = match.group("id")
            record["threadName"] = match.group("threadName")
            record["description"] = match.group("other")
            record["startLine"] = lineNo
            record["timestamp"] = master_rec.get("timestamp")

            
            
            details = parse_watch_dog_dump_other(record["description"])

            
            watched = 0
            
            if record["logType"] == "RUNNABLE":
                if i < len(rows):
                    waiting_for = rows[i+1]
                    if "WATCHED" in record["description"]:
                        watch = re.search(r'(\d+)ms', record["description"])
                        if watch:
                            watched = int(watch.group(1))
                else:
                    waiting_for = None
            elif details["thread_name"]:
                waiting_for = details["thread_name"]
            elif details["lock"]:
                waiting_for = details["lock"]
            else:
                waiting_for = None
            record["waiting_for"] = waiting_for
            record["watched"] = watched
            
                
            records.setdefault(record["logType"] +
                               record["description"], []).append(record)
            if record != None:
                collector.add(record)
                
            lastRecord = record
        lineNo = lineNo + 1
    if lastRecord:
        lastRecord["endLine"] = lineNo-1
        start = lastRecord["startLine"]-lineOffset;
        end = lastRecord["endLine"]-lineOffset
        lastRecord["details"] = rows[start:end]
        
    result = dict()
    for i in sorted(records.keys()):
        result[i] = sorted(records[i], key=lambda x: x["className"])
    return result


def filter():
    global records, searchResults, allThreads
    allThreads.clear()
    tree.delete(*tree.get_children())
    varStatus.set("Filtering results...")
    root.config(cursor="watch")
    root.update()
    searchResults = set_tree_data(records, '', varGroupByThread.get())
    varStatus.set("")
    root.config(cursor="")
    root.update()


def reset_filter():
    global initStartTime, initEndTime, searchResults
    varStartTime.set(initStartTime)
    varEndTime.set(initEndTime)
    varSearch.set("")
    searchResults.clear()
    TextArea.remove_all_tags()
    filter()


def drop(event):
    files = root.tk.splitlist(event.data)
    processFiles(files)


def scroll_to_line(treegrid, event):
    item = treegrid.selection()[0]
    values = treegrid.item(item, option='values')
    if len(values) > 5:
        line = int(values[5])
        TextArea.see(line)
        if searchResults and searchResults.get(line):
            #print(line, searchResults[line])
            TextArea.highlight_rows(
                lineNumbers=searchResults[line], tag_name="lookup")

            
def copy_from_treeview(treegrid, event):
    selection = treegrid.selection()
    copy_values = []
    
    for each in selection:
        values = []
        for col in range(0,5):
            try:
                value = treegrid.item(each)["values"][col]
                values.append(str(value))
            except:
                pass
        copy_values.append('\t'.join(values))
        
    copy_string = "\n".join(copy_values)
    #print(f"selection={copy_values}")
    pyperclip.copy(copy_string)


def popup_menu(event):
    tree.get_treeview().identify_row(event.y)
    popup1.post(event.x_root, event.y_root)
    

root = TkinterDnD.Tk()
root.title("Log analyzer")
root.grid()
root.state('zoomed')
keyboard.add_hotkey('ctrl+f', lambda: setFindFocus())
keyboard.add_hotkey('ctrl+t', lambda: showThreadPopup())
keyboard.add_hotkey('ctrl+d', lambda: open_thread_diagram())

topSection = PanedWindow(orient="vertical")
lastSearch = StringVar(root, value="")
searchResults = dict()
searchResultsIndex = 0
wholeFileData = []

varFatal = IntVar(root, value=1)
varErr = IntVar(root, value=1)
varWarn = IntVar(root, value=1)
varInfo = IntVar(root, value=1)
var_search_regexp = IntVar(root, value=0)
varSearch = StringVar(root, value="")
varDebug = IntVar(root, value=1)
varTrace = IntVar(root, value=1)
varStartTime = StringVar(root, value="")
varEndTime = StringVar(root, value="")
varStatus = StringVar(root, value='Ready')

varGroupByThread = BooleanVar(root, value=False)

initStartTime = ""
initEndTime = ""
records = dict()

currentDir = config.get_home_dir()

# TOOLBAR
c = Canvas(bd=1, highlightthickness=0, relief='ridge')
openBtn = Button(c, text="Open...", command=openFile)
openBtn.pack(side=LEFT, padx=3)
fatalBtn = Checkbutton(c, text="FATAL", variable=varFatal,
                       bg='#878686', onvalue=1, offvalue=0, command=filter)
errorBtn = Checkbutton(c, text="ERROR", variable=varErr,
                       bg='#EC0E4B', onvalue=1, offvalue=0, command=filter)
warnBtn = Checkbutton(c, text="WARN", variable=varWarn,
                      bg='#83D476', onvalue=1, offvalue=0, command=filter)
infoBtn = Checkbutton(c, text="INFO", variable=varInfo,
                      bg='#0AE2DC', onvalue=1, offvalue=0, command=filter)
debugBtn = Checkbutton(c, text="DEBUG", variable=varDebug,
                       bg='#F0F938', onvalue=1, offvalue=0, command=filter)
traceBtn = Checkbutton(c, text="TRACE", variable=varTrace,
                       bg='#c542f5', onvalue=1, offvalue=0, command=filter)

toolbar = Canvas(c, bd=0, highlightthickness=0)

Label(toolbar, name='findLabel', text='Fulltext:').pack(side=LEFT)
inp_filter = Entry(toolbar, width=50, textvariable=varSearch)
inp_filter.bind('<Return>', lambda event: filter())
# inp_filter.configure(state='disabled')
inp_filter.pack(side=LEFT, fill=BOTH, expand=1)
chb_case_sensitive = Checkbutton(
    toolbar, text=".*", variable=var_search_regexp, onvalue=1, offvalue=0, command=filter)

chb_case_sensitive.pack(side=LEFT, padx=3)

inp_start_time = Entry(c, textvariable=varStartTime, width=25)
inp_start_time.bind('<FocusOut>', lambda e: filter())
inp_start_time.bind('<Return>', lambda e: filter())
inp_start_time.configure(state='disabled')

inp_end_time = Entry(c, textvariable=varEndTime, width=25)
inp_end_time.bind('<FocusOut>', lambda e: filter())
inp_end_time.bind('<Return>', lambda e: filter())
inp_end_time.configure(state='disabled')

btn_filter = Button(c, text="Filter", command=filter)
btn_filter.configure(state='disabled')

btn_reset = Button(c, text="Reset", command=reset_filter)
btn_reset.configure(state='disabled')

chb_group_by_thread = Checkbutton(
    c, text="Group by thread", variable=varGroupByThread, onvalue=True, offvalue=False, command=filter)


fatalBtn.pack(side=LEFT, padx=1)
errorBtn.pack(side=LEFT, padx=1)
warnBtn.pack(side=LEFT, padx=1)
infoBtn.pack(side=LEFT, padx=1)
debugBtn.pack(side=LEFT, padx=1)
traceBtn.pack(side=LEFT, padx=1)

toolbar.pack(side=LEFT)

Label(c, text='Show from: ').pack(side=LEFT)
inp_start_time.pack(side=LEFT)
Label(c, text='Show to: ').pack(side=LEFT)
inp_end_time.pack(side=LEFT)
btn_filter.pack(side=LEFT, padx=5)
btn_reset.pack(side=LEFT, padx=5)

chb_group_by_thread.pack(side=LEFT)

c.pack(fill="both")

Tooltip(chb_case_sensitive, "Use Regular Expression")
Tooltip(inp_start_time, "Filter from time")
Tooltip(inp_end_time, "Filter to time")
Tooltip(chb_group_by_thread, "Group items by thread name")


tree = CustomTreeView(root, scroll_to_line, drop, copy_from_treeview)


def setFindFocus():
    inp_filter.focus()


def get_content_of_log_row(values):
    if len(values) > 5:
        start = int(values.get("startLine"))-1
        end = int(values.get("endLine"))
        return wholeFileData[start:end]


def copy_to_clipboard():
    item = tree.selection()[0]
    root.clipboard_clear()
    values = tree.get_treeview().item(item, option='values')
    res = ''.join(get_content_of_log_row(values))
    root.clipboard_append(res)


def open_children(parent, openChild):
    tree.get_treeview().item(parent, open=openChild)
    for child in tree.get_children(parent):
        open_children(child, openChild)


def open_nodes():
    for node in tree.get_children():
        open_children(node, True)


def danger_nodes():
    for node in tree.get_children():
        if tree.tag_has("ERROR_critical", node):
            open_children(node, True)


def close_nodes():
    for node in tree.get_children():
        open_children(node, False)


def open_slave_window(data, threadName):
    if not data:
        messageBox.showerror(title="Warning", message="No record related to the thread "+threadName+"found")
    else:
        dlg = TreeDialog(root, "Detail of thread "+threadName, copy_from_treeview, scroll_to_line, data)
        dlg.show()


def showThreadPopup():
    def run_dialog():
        threadName = simpledialog.askstring("Input", "Set thread name")
        if threadName is not None:
            open_thread_detail(threadName)
        else:
            return
    root.after(0, run_dialog)

def open_thread_detail(threadName):
    if threadName == None:
        return
    data = allThreads.getRecords(threadName)
    open_slave_window(data, threadName)

def show_thread_records():
    global tree
    item = tree.selection()[0]
    values = tree.get_treeview().item(item, option='values')
    threadName = values[tree.get_treeview()["columns"].index("threadName")]
    
    open_thread_detail(threadName)

def open_thread_diagram():
    global tree
    def run_dialog():
        global tree
        item = tree.selection()[0]
               
        values = tree.get_treeview().item(item, option='values')
        threads = ThreadDump()
        rec = get_rec_from_tree(values)
        parse_watch_dog_dump(rec, threads)
        
        threadName = values[tree.get_treeview()["columns"].index("threadName")]
        yesno = messageBox.askyesno("Confirmation", "Do you want to use catalina thread filtering?")
        
        tv = ThreadDependencyViewer(threads.getAllRecords(), filter_catalina=yesno, title=rec["dateTime"])
        tv.run()
    root.after(0, run_dialog)

def get_rec_from_tree(tup):
    rec = {}
    keys = ["dateTime", "logType", "className", "threadName", "description", "startLine", "endLine"]
    for i, key in enumerate(keys):
        if i < len(tup):
            val = tup[i]
            if key in ["startLine", "endLine"]:
                try:
                    val = int(val)
                except (ValueError, TypeError):
                    val = 0  # fallback value
            rec[key] = val
        else:
            print(tup)

    #print("Tuple:", tup)
    #print("Keys:", keys)
    #print("Record:", rec)
    return rec


# tree context menu
popup1 = Menu(tree, tearoff=0)
#popup1.add_command(command=copy_to_clipboard, label="Copy")
popup1.add_command(command=open_nodes, label="Expand all")
popup1.add_command(command=close_nodes, label="Collapse all")
popup1.add_command(command=show_thread_records, label="Watch thread")

tree.get_treeview().bind('<Button-3>', popup_menu)


# workaround to coloring rows in TreeView
style = ttk.Style()
style.map('Treeview', foreground=fixed_map(
    'foreground'), background=fixed_map('background'))
style.configure("mystyle.Treeview", highlightthickness=0,
                bd=0, font=('Calibri', 11))
style.configure("mystyle.Treeview.Heading", font=(
    'Calibri', 13, 'bold'))  # Modify the font of the headings
style.layout("mystyle.Treeview", [
             ('mystyle.Treeview.treearea', {'sticky': 'nswe'})])


TextArea = TextWithLineNumbers(root, height=800)


topSection.add(tree, height=400)
topSection.add(TextArea, height=200)
topSection.pack(fill="both", expand=True)


statusBar = Label(
    root,
    width=380,
    textvariable=varStatus,
    name='statusBar',
    anchor='w',
    relief="sunken"

).pack(side=LEFT)


root.mainloop()
