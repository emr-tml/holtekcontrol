# holtekcontrol
A small Linux command-line tool to set lighting, polling rate and DPI on mice with the 04d9:a09f chip.

Tested on the E-Signal LUOM G10 and it works perfectly.
# Features
Lighting modes: static, breathe, yoyo, rainbow

Custom colors in RRGGBB format

Polling rate: 1000, 500, 250, 125 Hz

4-stage DPI setting (experimental)

# Requirements
x86_64 Linux

A mouse with USB ID 04d9:a09f (check with lsusb)

The program must be run with sudo, because it accesses the USB device directly.

The prebuilt binary does not need Python.

# Installation on your system (optional)
In the download folder:
sudo install -m 755 ./holtekcontrol /usr/local/bin/holtekcontrol

To uninstall:
sudo rm /usr/local/bin/holtekcontrol

To run without installing:
chmod +x holtekcontrol
sudo ./holtekcontrol rainbow

# Usage
sudo holtekcontrol static

sudo holtekcontrol breathe 00ff00

sudo holtekcontrol yoyo 0000ff

sudo holtekcontrol rainbow

sudo holtekcontrol ff0000

sudo holtekcontrol hz 1000

sudo holtekcontrol 800 1300 2000 3000 (for 4 DPI presets on the E-Signal LUOM G10, may not work on your mouse.)

holtekcontrol help

All four DPI values must be given together. Each must be between 100 and 12000, in steps of 100. Can be different on your mouse.

# Warnings
· Settings are written permanently to the mouse. There is no factory reset.

· The DPI encoding comes from a different mouse with the same chip and may not work on every model that has the same ID. It overwrites the existing DPI table.

· Several brands share this USB ID, so effects may behave differently.

· If you get a "GLIBC ... not found" error on an older distribution, rebuild the program on that system.

· If you get "Key not found", unplug the mouse and plug it back in.

# Credits
Protocol information comes from these projects:

https://github.com/salahmak/holtek-a09f-config

https://github.com/p741633/solakaka-sm809-custom-driver

https://github.com/Obstinus/luomctl
