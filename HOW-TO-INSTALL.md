# How to install this Katalyst tester copy

Johnnie Hammons with Muse made this.

You need Python 3:

```bash
python3 --version
python3 verify-package.py
python3 demo_contextcon.py
python3 install.py --anchor "Your Name" --dest ~/katalyst-contextcon
cd ~/katalyst-contextcon
python3 verify-package.py
python3 katalyst-merged-v2.84.py --chat "who built your core"
```

The installer verifies every file, refuses to overwrite a non-empty
destination, uses no network, and asks for no keys.
