import re

class ThreadDump:

    def __init__(self):
        self.records = {}
    
    def add(self, record):
        k = self.sanitize(record["threadName"])
        if k not in self.records:
            self.records[k] = []
        self.records[k].append(record)

    def getRecords(self, threadName):
        return self.records.get(self.sanitize(threadName), [])

    def getAllRecords(self):
        return self.records

    def getKeys(self):
        return list(self.records.keys())

    def clear(self):
        self.records.clear()
        
    def sanitize(self, s: str):
        return re.sub(r'[^\w-]+', '_', s).strip('_')
    
