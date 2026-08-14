# Binomial Tree Pricer

A Streamlit front-end over a Cox–Ross–Rubinstein (CRR) binomial lattice, built on
[derivkit](https://github.com/skavvathas/derivkit).

## Running the app

With the bundled virtual environment:

```bash
.venv/bin/streamlit run app.py
```

Or activate it first:

```bash
source .venv/bin/activate
streamlit run app.py
```

Either way the app serves at http://localhost:8501.

## Setting up from scratch

If there is no `.venv` yet:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install streamlit plotly numpy
pip install git+https://github.com/skavvathas/derivkit.git
```

## Static prototype

`index.html` is a self-contained HTML mock-up of the same interface — no server
required, just open it in a browser:

```bash
open index.html
```
