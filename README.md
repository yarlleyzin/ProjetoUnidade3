# Event Manager

A command-line event manager written in Python as coursework. The program's interface is in Portuguese.

## What it does

- **Accounts:** participant and administrator sign-up, with e-mail, password and minimum age checks, plus login.
- **Events:** administrators create and remove events. Anyone can list them or search by name.
- **Registration:** participants join events while tickets last, then rate them from 1 to 5.
- **Reports:** attendees per event, revenue, average rating, a bar chart of attendance and a text file export.

## Run it

You need Python 3. The bar chart also needs [Matplotlib](https://matplotlib.org); everything else works without it.

```bash
pip install -r requirements.txt
python projetouni3.py
```

## Test it

```bash
python -m unittest discover -s tests
```

## Structure

| Path | Contents |
|:--|:--|
| `projetouni3.py` | Menu and program flow |
| `Funções/__init__.py` | Validation, events, registrations and reports |
| `tests/` | Automated tests |

## Limits

This is a learning project. Data stays in memory and is lost when the program closes, and passwords are not encrypted, so don't use real ones.

---

**Em português:** gerenciador de eventos em linha de comando, feito em Python como atividade acadêmica.
