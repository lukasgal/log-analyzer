import configparser
import os
from Singleton import Singleton
import logging

logger = logging.getLogger(__name__)

@Singleton
class Config():
    _config = None

    
    def __init__(self):
        self._config = configparser.ConfigParser()
        self.load()

    def load(self, file_name="config.cfg"):
        if not os.path.exists(file_name):
            logger.error("Configuration file " +
                            file_name+" doesn't exists")
            raise Exception("Configuration file " +
                            file_name+" doesn't exists")

        self._config.read(file_name)
        print('Config loaded:'+os.path.abspath(file_name))

    def get_log_regexp(self):
        patternsCfg = self._config.items("LOG_REGEXP")
        if len(patternsCfg) == 0:
            logger.error("Config doesn't contain any regular expression to parse file.")
            raise Exception(
                "Config doesn't contain any regular expression to parse file.")

        return patternsCfg

    def get_group_by(self):
        group_by_cfg = self._config["TREE"]["group_by"]

        return group_by_cfg.split(",")

    def get_date_time_formats(self):
        return self._config["DATE_TIME_FORMAT"]

    def get_home_dir(self):
        dir = self._config["GENERAL"]["home_dir"]
        return dir if dir != None else "./"
