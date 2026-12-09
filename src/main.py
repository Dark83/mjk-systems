# -*- coding: utf-8 -*-
"""MJK Systems v2 — entry point."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import build_app, MainWindow

def main():
    app = build_app()
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
