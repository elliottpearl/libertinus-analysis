# Python Development Environments

This project uses **three separate Python virtual environments** (the third, for psautohint, is in section 4), because the system FontForge module is compiled for **Python 3.11**, while the rest of the project uses **modern Python (3.12+)** and modern versions of `fonttools`, `uharfbuzz`, and other dependencies.

The first two install dependencies from **`pyproject.toml`**, ensuring consistent versions across the project.

---

# 1. Normal Development Environment (Python 3.12+, no FontForge)

This is the environment used for all regular development.  
It does **not** include FontForge and does **not** need Python 3.11.

VS Code should automatically activate this environment.

### Create the environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

(`pip install -e .` installs dependencies from `pyproject.toml`.)

### Activate it (normal workflow)

```bash
source .venv/bin/activate
```

### Deactivate it

```bash
deactivate
```

This environment remains clean and modern.  
Use it for everything except scripts that import `fontforge`.

---

# 2. FontForge‑Dedicated Environment (Python 3.11)

This environment is only for scripts that import the system FontForge module.

FontForge on this system is compiled for:

```
libpython3.11.so.1.0
```

so the venv must use **Python 3.11**.

### Create the environment

```bash
python3.11 -m venv .venv-fontforge
source .venv-fontforge/bin/activate
pip install -e .
```

### Inject the system FontForge module

FontForge cannot be installed via pip.  
Instead, symlink the system module into the venv:

```bash
ln -s /usr/lib/python3/dist-packages/fontforge*.so \
      .venv-fontforge/lib/python3.11/site-packages/
```

### Activate it (when running fontforge scripts)

```bash
source .venv-fontforge/bin/activate
```

### Deactivate it

```bash
deactivate
```

Use this environment for:

```
run_print_implied_anchors.py
run_print_implied_cap_marks.py
```

or any script that imports `fontforge`.

---

# 3. Switching Between Environments

You can freely switch between the first two environments; the third is never activated.  
There is no need to delete or recreate them.

### Normal → FontForge

```bash
# if normal venv is active
deactivate

source .venv-fontforge/bin/activate
```

### FontForge → Normal

```bash
deactivate

source .venv/bin/activate
```

---

# 4. psautohint Environment

The patch hints glyphs with **psautohint 2.4.0**, the tool the Libertinus 7.051 release was hinted with.
It has been superseded by `otfautohint` (in AFDKO), which gives different hints. It installs from source and
is kept apart with an older fontTools. No need to activate it: `font_hinting.py` calls `.venv-psautohint/bin/psautohint`.

```bash
python3.11 -m venv .venv-psautohint
.venv-psautohint/bin/pip install 'setuptools<70' wheel 'psautohint==2.4.0' 'fonttools==4.53.1'
```
