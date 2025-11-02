import time
import sys
from colorama import Fore, Style

def exit_program():
    message = "Exiting"
    duration = 2.5
    interval = 0.5
    dots = ["   ", ".  ", ".. ", "..."]
    i = 0
    end_time = time.time() + duration

    while time.time() < end_time:
        sys.stdout.write(Fore.RED + "\r" + message + dots[i % len(dots)] + Style.RESET_ALL)
        sys.stdout.flush()
        i += 1
        time.sleep(interval)

    print()
