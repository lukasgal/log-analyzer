from datetime import datetime
import re


def unify_date_time_format(str, format=None):
    if format != None:
        str = datetime.strptime(str, format).strftime("%Y/%m/%d %H:%M:%S.%f")

    return str.replace("-", "/").replace(",", ".")


DATE_TIME_REGEXP = re.compile(
    "(\d{4}/\d{2}/\d{2} \d{1,2}:\d{1,2})(:\d{,2})?(\.\d{,3})?")


def get_timestamp(str):
    try:
        str = unify_date_time_format(str)
        match = DATE_TIME_REGEXP.search(str)
        base = str
        sec = ":00"
        ms = ".000"
        if match:
            base = match.group(1)
            if match.group(2) != None:
                sec = match.group(2)
            if match.group(3) != None:
                ms = match.group(3)
            str = base+sec+ms
        return datetime.timestamp(datetime.strptime(str, "%Y/%m/%d %H:%M:%S.%f"))

    except:
        raise Exception("Wrong format of date time " + str +
                        ".\n Expected format is 'Y/m/d H:M:S.f'")


def get_time(str):
    pattern = re.compile("(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", re.I)
    m = pattern.search(str)
    if(m):
        return m.group(1)
    return str


def convert_milis(millis):
    millis = int(millis)
    seconds = (millis/1000) % 60
    seconds = int(seconds)
    minutes = (millis/(1000*60)) % 60
    minutes = int(minutes)
    hours = (millis/(1000*60*60)) % 24
    return ("%02d:%02d:%02d" % (hours, minutes, seconds))
