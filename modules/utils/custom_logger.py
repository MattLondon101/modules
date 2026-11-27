import logging
import os
import sys
from pathlib import Path

# =====================================================================
# CUSTOM HANDLER CLASSES
# =====================================================================

class FlushFileHandler(logging.FileHandler):
    """
    A custom FileHandler that forces log entries to be written immediately 
    to disk. Standard Python file logging caches text data in memory before 
    writing it. By flushing immediately, we guarantee that logs are safe 
    on disk even if the program abruptly crashes or loses power.
    """
    def emit(self, record):
        # 1. Trigger the standard behavior to process and write the log record
        super().emit(record)
        # 2. Force clearance of internal buffers, writing data instantly to disk
        self.flush()

class FlushStreamHandler(logging.StreamHandler):
    """
    A custom StreamHandler that forces log entries to be output instantly 
    to the terminal (sys.stdout). This ensures real-time visibility in 
    interactive terminals or Docker container logs without buffer delays.
    """
    def emit(self, record):
        # 1. Trigger the standard behavior to output the log record to the stream
        super().emit(record)
        # 2. Force the stream buffer to flush so text displays instantly
        self.flush()

# =====================================================================
# LOGGER CONFIGURATION FUNCTION
# =====================================================================

def setup_logger(
    logger_file_path=None,      # Path where the log file will be saved
    logger_name=__name__,       # Unique identifier string for this specific logger instance
    file_level=logging.DEBUG,   # Minimum severity level required to write to the file
    console_level=logging.DEBUG,# Minimum severity level required to output to the console
    show_time=True,             # Toggle inclusion of timestamps in logs
    show_level=True,            # Toggle inclusion of log levels (e.g., INFO, ERROR)
    show_location=True,         # Toggle inclusion of filename and code line numbers
    show_message=True,          # Toggle inclusion of the actual log text message
    use_file=True,              # Global switch to enable or completely disable file logging
    use_console=True            # Global switch to enable or completely disable terminal logging
):
    """
    Assembles, configures, and activates a highly customizable logging system. 
    It supports simultaneous terminal and disk output, formatting structures, 
    and sets up an automated handler for unexpected system errors.
    """
    
    # -----------------------------------------------------------------
    # STEP 1: DYNAMICALLY BUILD THE LOG FORMAT STRING
    # -----------------------------------------------------------------
    parts = []
    
    # Add a timestamp block: '2026-11-08 23:12:00,123'
    if show_time:
        parts.append("%(asctime)s")
        
    # Add a severity label block: 'INFO', 'DEBUG', 'WARNING', 'ERROR'
    if show_level:
        parts.append("%(levelname)s")
        
    # Add script file origin and line number tracker: 'main.py:42'
    if show_location:
        parts.append("%(filename)s:%(lineno)d")
        
    # Add the core text message submitted by the user
    if show_message:
        parts.append("%(message)s")

    # Connect all selected components using a hyphen delimiter ' - '
    # Resulting layout look: 'TIMESTAMP - LEVEL - FILE:LINE - MESSAGE'
    log_format = " - ".join(parts)
    
    # Initialize Python's formatter engine using the newly generated template
    formatter = logging.Formatter(log_format)

    # -----------------------------------------------------------------
    # STEP 2: INITIALIZE THE LOGGER OBJECT AND FLUSH OLD CONFIGS
    # -----------------------------------------------------------------
    # Create or retrieve the singleton logger instance mapped to the given name
    logger = logging.getLogger(logger_name)
    
    # Set internal master threshold to catch EVERYTHING at first. Individual 
    # handlers (file/console) will filter out lower importance logs later.
    logger.setLevel(logging.DEBUG)

    # Remove any existing, residual handlers on this logger to prevent duplicate 
    # printouts if setup_logger is accidentally invoked multiple times.
    if logger.hasHandlers():
        logger.handlers.clear()

    # -----------------------------------------------------------------
    # STEP 3: CONFIGURE FILE WRITING OPERATION
    # -----------------------------------------------------------------
    if use_file and logger_file_path:
        # Extract the directory hierarchy path leading up to the file name
        log_dir = os.path.dirname(logger_file_path)
        
        # Safely generate the directory structure on disk if it does not exist yet
        os.makedirs(log_dir, exist_ok=True)
        
        # Initialize our custom unbuffered file handler. 
        # mode='w' wipes clean any old log file from previous runs and starts fresh.
        file_handler = FlushFileHandler(logger_file_path, mode='w')
        
        # Assign the string blueprint template to this handler
        file_handler.setFormatter(formatter)
        
        # Apply the explicit filtering barrier level chosen for file storage
        file_handler.setLevel(file_level)
        
        # Bind this fully equipped disk-writer handler to our core logger
        logger.addHandler(file_handler)

    # -----------------------------------------------------------------
    # STEP 4: CONFIGURE TERMINAL CONSOLE OUTPUT
    # -----------------------------------------------------------------
    if use_console:
        # Initialize our custom unbuffered terminal tracker aimed at standard output
        console_handler = FlushStreamHandler(sys.stdout)
        
        # Apply identical string formatting blueprint to keep layouts matching
        console_handler.setFormatter(formatter)
        
        # Apply the explicit filtering barrier level chosen for terminal display
        console_handler.setLevel(console_level)
        
        # Bind this terminal stream handler to our core logger
        logger.addHandler(console_handler)

    # -----------------------------------------------------------------
    # STEP 5: SILENCE NOISY THIRD-PARTY LIBRARIES
    # -----------------------------------------------------------------
    # Force heavy web/network packages to only speak when something goes wrong (WARNING or higher).
    # This prevents tons of connection debug spam from drowning out your program logs.
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)

    # -----------------------------------------------------------------
    # STEP 6: ORCHESTRATE A GLOBAL CRASH INTERCEPTOR HOOK
    # -----------------------------------------------------------------
    def log_uncaught_exceptions(exc_type, exc_value, exc_traceback):
        """
        Intercepts any error that slips past standard try/except code blocks 
        right before the script terminates. It funnels the crash information 
        directly into our secure logging handlers.
        """
        # If the user hits Ctrl+C (KeyboardInterrupt), ignore it and allow 
        # the standard terminal termination system to handle the manual exit cleanly.
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
            
        # For genuine unexpected crashes, convert the entire traceback data map 
        # into a cleanly structured logging statement under the 'ERROR' channel.
        logger.error("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))

    # Swap Python's default runtime error printing mechanism out for our new custom handler
    sys.excepthook = log_uncaught_exceptions

    # -----------------------------------------------------------------
    # STEP 7: PRINT SYSTEM DIAGNOSTIC CONFIRMATION TO TERMINAL
    # -----------------------------------------------------------------
    print(f"[LOGGER SETUP] Logger level: {logger.level}")
    print(f"[LOGGER SETUP] Format: {log_format}")
    if use_file:
        print(f"[LOGGER SETUP] File handler: {logger_file_path}, level: {file_level}")
    if use_console:
        print(f"[LOGGER SETUP] Console handler level: {console_level}")

    # Return the fully operational engine out to the application script
    return logger
