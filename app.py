import pyfiglet
import ctypes
import time
from math import sin, pi, dist
import os
import msvcrt
import sys

class Menu:
    def __init__(self, options, border_w, border_h, border_x=0, border_y=0):
        self.options = options
        self.selected = 0
        self.border_w = border_w
        self.border_h = border_h
        self.border_x = border_x
        self.border_y = border_y

        # Positioning inside border
        self.start_y = border_y + 2   # skip top border line
        self.start_x = border_x + 2   # skip left border line

    def display(self):
        """Draw menu with > indicator and background for selection."""
        for i, option in enumerate(self.options):
            text_x = self.start_x
            text_y = self.start_y + i

            # Move cursor
            print(f"\033[{text_y};{text_x}H", end="")

            if i == self.selected:
                # Gray background, white text
                print(f"\033[48;2;60;60;60m\033[97m> {i+1}) {option:<20}\033[0m", end="")
            else:
                # Normal
                print(f"  {i+1}) {option:<20}  ", end="")

        sys.stdout.flush()

    def run(self):
        """Loop until Enter pressed, return selected index."""
        while True:
            self.display()
            key = msvcrt.getch()

            if key == b'\xe0':  # arrow keys
                key = msvcrt.getch()
                if key == b'H':  # Up
                    self.selected = (self.selected - 1) % len(self.options)
                elif key == b'P':  # Down
                    self.selected = (self.selected + 1) % len(self.options)
            elif key == b'\r':  # Enter
                return self.selected

def main() -> None:
    os.system('mode 128, 32')
    # hide cursor and clear screen
    print("\033[?25l", end="")
    print("\033[2J\033[H", end="")
    
    # create banner
    BANNER = """
████ ██    ██ ████ ████████ 
 ██  ███   ██  ██     ██    
 ██  ████  ██  ██     ██    
 ██  ██ ██ ██  ██     ██    
 ██  ██  ████  ██     ██    
 ██  ██   ███  ██     ██    
████ ██    ██ ████    ██    
"""[1:-1]

    # intro animation
    duration = 1.0
    animate(duration, BANNER)

    # print border
    w, h = 96, 20
    border_x = (128 - w) // 2
    border_y = 10
    print_border(w, h)

    # Run menu inside border
    choice = -1
    MainMenu = Menu([
        "Active Windows",
        "Unpin Edge",
        "Install Chrome",
        "Install Discord",
        "All of the Above",
        "Exit"
    ], w, h, border_x, border_y)

    activated = \
    unpinned = \
    chrome = \
    discord = False

    def _activeWindows():
        global activated
        cmd = (
            'powershell -Command '
            '"Start-Process PowerShell -ArgumentList '
            '\'-NoProfile -Command \"& ([ScriptBlock]::Create((New-Object Net.WebClient).DownloadString(\\\"https://get.activated.win\\\"))) /HWID /S\" }\' '
            '-Verb RunAs"'
        )
        os.system(cmd)
        activated = True
    def _unpinEdge():
        global unpinned
        os.system('powershell -Command "$s=New-Object -ComObject Shell.Application; $f=$s.Namespace(\'shell:TaskBar\'); $i=$f.Items() | Where-Object { $_.Name -eq \'Microsoft Edge\' }; if ($i) { $i.InvokeVerb(\'unpin from taskbar\') }"')
        unpinned = True
    def _installChrome():
        global chrome
        os.system('powershell -Command "Invoke-WebRequest -Uri \'https://dl.google.com/chrome/install/latest/chrome_installer.exe\' -OutFile \'%TEMP%\\chrome_installer.exe\'; Start-Process \'%TEMP%\\chrome_installer.exe\' -ArgumentList \'/silent /install\' -Wait; Remove-Item \'%TEMP%\\chrome_installer.exe\'"')
        chrome = True
    def _installDiscord():
        global discord
        os.system('powershell -Command "Invoke-WebRequest -Uri \'https://discord.com/api/download?platform=win\' -OutFile \'%TEMP%\\discord_installer.exe\'; Start-Process \'%TEMP%\\discord_installer.exe\' -ArgumentList \'/S\' -Wait; Remove-Item \'%TEMP%\\discord_installer.exe\'"')
        discord = True
    
    while choice != len(MainMenu.options)-1:
        if choice == 0 and not activated: _activeWindows()
        elif choice == 1 and not unpinned: _unpinEdge()
        elif choice == 2 and not chrome: _installChrome()
        elif choice == 3 and not discord: _installDiscord()
        elif choice == 4 and not (activated or unpinned or chrome or discord):
            _activeWindows()
            _unpinEdge()
            _installChrome()
            _installDiscord()
        choice = MainMenu.run()

    # reset text, show cursor
    print("\033[0m\033[?25h", end="")
    print("\033[2J\033[H", end="")

def animate(duration: float, banner: str) -> None:
    start = time.time()
    curr = start
    lines = banner.splitlines()
    max_y = len(lines)-1
    max_x = len(lines[0])-1
    max_dist = dist((0,0), (max_x, max_y))
    while curr - start < duration:
        # sine diff
        t = clamp((curr-start)/duration, 0, 1)

        # apply colors
        _out = "\n"*1
        for y in range(max_y+1):
            _out += " "*((128-max_x)//2)
            for x in range(max_x+1):
                if lines[y][x] == "█":
                    _out += "\033[38;2;{};{};{}m{}".format(
                            *sine_inter_color(
                                (0,0,0),
                                linear_inter_color((255,0,255), (255,127,0), dist((x,y), (max_x, max_y))/max_dist),
                                t
                            ),
                            lines[y][x]
                        )
                else:
                    _out += lines[y][x]
            _out += "\n"

        # clear and pring
        clear_screen()
        print(_out)
        curr = time.time()

def str_to_banner(text):
    # Generate ASCII art
    ascii_banner = pyfiglet.figlet_format(text, font="banner3", width=9999).__str__().replace("#", "█")
    
    # add outline
    return ascii_banner

def clear_screen():
    print("\033[3J\033[H", end="")

def linear_inter_color(color1, color2, t):
    return (
        int(clamp(color1[0] + (color2[0] - color1[0]) * t, 0, 255)),
        int(clamp(color1[1] + (color2[1] - color1[1]) * t, 0, 255)),
        int(clamp(color1[2] + (color2[2] - color1[2]) * t, 0, 255))
    )

def sine_inter_color(c1, c2, t):
    modded_t = (sin((t-0.5)*pi)+1)/2
    return linear_inter_color(c1, c2, modded_t)

def clamp(v, min_v, max_v):
    return min(max_v, max(min_v, v))

def print_border(w,h):
    border = ("┏" + "━"*(w-2) + "┓\n" + \
        ("┃" + " "*(w-2) + "┃\n")*(h-2) + \
        "┗" + "━"*(w-2) + "┛\n").splitlines()
    _out = " "*((128-96)//2)
    maxd = dist((0,0), (w-1,h-1))
    for y in range(h):
        for x in range(w):
            if border[y][x] != " ":
                _out += "\033[38;2;{};{};{}m{}".format(*linear_inter_color((255,0,255), (255,127,0), dist((x,y),(w-1,h-1))/maxd),border[y][x])
            else:
                _out += " "
        _out += "\n" + " "*((128-96)//2)
    print(_out + "\033[0m",end="")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)