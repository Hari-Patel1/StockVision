import os
import time
from colorama import Fore, Style
from features.exit import exit_program
from features.help import help_program
from features.validateStock import validate_symbol


os.system('cls' if os.name == 'nt' else 'clear')

# You can color different parts:

# # Fore.CYAN for headings
# # Fore.YELLOW for prompts
# # Fore.GREEN for success messages
# # Fore.RED for errors or exit



print(Fore.CYAN + "Welcome to your CLI Stock Assistant" + Style.RESET_ALL)

while True:
    print("Type 'help' or 'h' to get started")
    print("Type 'quit' or 'q' to exit")
    Input = input(Fore.YELLOW + "Enter a Ticker Symbol to get started: " + Style.RESET_ALL)

    if Input.lower() == "quit" or Input.lower() == "q":
        exit_program()
        break

    if Input.lower() == "help" or Input.lower() == "h":
        help_program()
        
        
    else:
        os.system('cls' if os.name == 'nt' else 'clear')
        validate_symbol(Input)
        time.sleep(2)

