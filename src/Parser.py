import os
import re
import logging
from typing import List
from AbstractObserve import Subject, Observer
from DateUtils import unify_date_time_format, get_timestamp

logger = logging.getLogger(__name__)

class Parser(Subject):

    _state: int = None

    
    _observers: List[Observer] = []

    _current_line_number = 1

    def __init__(self, filenames: List[str], group_by: List[str], patterns, dateTimeFormats) -> None:
        self._patterns = patterns
        self._dateTimeFormats = dateTimeFormats
        self._log_rows = dict()
        self._all_rows = []
        self._filenames = filenames
        self._lastTime = None
        self._startTime = None
        self._group_by = group_by
        self._sort_files()

    def _sort_files(self):
        sorted_files = dict()
        for filename in self._filenames:
            sorted_files.setdefault(filename, os.path.getmtime(filename))

        sorted_files = sorted(sorted_files.items(), key=lambda x: x[1])
        self._filenames = map(lambda item: item[0], sorted_files)

    def parse(self) -> None:
        for file in self._filenames:
            self._state = "Loading file "+file
            self.notify()
            self._parse_file(file)
        #print(self._all_rows)
        #print(self._log_rows)

    def choose_pattern(self, line):
        for i in self._patterns:
            pattern = re.compile(i[1], re.I)
            if pattern.search(line):
                return i

    def _parse_file(self, filename: str) -> None:
        pattern = None
        recKey = None
        dateFormat = None

        with open(filename, "r") as lines:
            logger.info(filename)
            # add info about file
            self._all_rows.append("\n")
            self._all_rows.append("--- CONTENT OF FILE "+filename + " ---\n")
            self._all_rows.append("\n")

            self._current_line_number += 3
            lastRow = None
            l = 0
            for line in lines:
                l+=1;
                # the log format hasn't been recognized yet
                if pattern == None:
                    patternCfg = self.choose_pattern(line.strip())
                    if patternCfg != None:
                        pattern = re.compile(patternCfg[1], re.I)
                        dateFormat = self._dateTimeFormats[patternCfg[0]]
                    else:
                        print(line)
                        raise Exception(
                            "The file "+filename+" cannot be processed. File contains data in unknown format.\nLine:["+str(l)+"]\n"+line)
                        
                if line == lastRow:
                    continue;
                # add current line to self._all_rows
                self._all_rows.append(line)
                lastRow = line if line != '\n' else lastRow
                m = pattern.search(line)

                if m:
                    if recKey != None:
                        item = self._log_rows[recKey][-1]
                        item["endLine"] = self._current_line_number-1

                    record = {}
                    time = unify_date_time_format(
                        m.group('dateTime').strip(), dateFormat)

                    self._lastTime = time
                    logType = m.group('logType').strip()
                    className = m.group('className').strip()
                    threadName = m.group('threadName').strip()
                    description = m.group('description').strip()

                    record["dateTime"] = time
                    record["logType"] = logType
                    record["className"] = className
                    record["threadName"] = threadName
                    record["description"] = description
                    record["startLine"] = self._current_line_number
                    record["endLine"] = self._current_line_number
                    record["timestamp"] = get_timestamp(time)

                    recKey = "".join(
                        list(map(lambda grp: record[grp], self._group_by)))

                    self._log_rows.setdefault(recKey, []).append(record)

                    if self._current_line_number == 4:
                        self._startTime = time

                self._current_line_number += 1

            item = self._log_rows[recKey][-1]
            item["endLine"] = self._current_line_number-1

            if not self._all_rows[-1].endswith("\n"):
                self._all_rows[-1] = self._all_rows[-1] + "\n"
                #self._current_line_number -= 1

            lines.close()

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        self._observers.remove(observer)

    def notify(self) -> None:
        for observer in self._observers:
            observer.update(self)
