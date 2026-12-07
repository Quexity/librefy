import os, sys
dependencies = ['yt-dlp'] #all names for dependencies from PyPI
needed = []

def confirm(x): #just to run y/n confirmations because im sick of making for loops
    done= False
    while done == False:
        a = input(x)
        if a == 'y':
            done = True
            return True
        elif a == 'n':
            print("Exiting program.")
            done = True
            sys.exit()
        else:
            print("Please enter y or n")


for cur in dependencies:
    if os.system(f'which {cur}') != 0:
        needed.append(cur)
        # check which dependencies are installed

if len(needed) != 0:
    print(f"missing {len(needed)} dependencies.")
    if confirm("install them now? (y/n): "):
        os.system(f'python3 -m pip install -U {str(needed).replace('[','').replace(']','').replace(',','')}')
        # install missing dependencies with pip

if confirm("all packages installed, continue with installation? (y/n): "):
    print('asdas')