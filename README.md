# pepgraph

A command-line interface written in Python used to extract and evaluate decision-making graphs from proposal state changes.

### Purpose

_pepgraph_ is designed to analyze a dataset of enhancement proposals of OSS projects. It scrapes GitHub revisions, mailing lists and discussion fora used to maintain Python Enhancement Proposals (PEPs) and Pandas Enhancement Proposals (PDEPs) and stores the results into a database for easy access.

This program was designed as part of the CSE3000 Research Project course (2026) at the Faculty of Electrical Engineering, Mathematics and Computer Science at Delft University of Technology.

### Usage

Prerequisites:
- [uv](https://docs.astral.sh/uv/)
- [git](https://git-scm.com/)
- A local copy of the [enhancement proposal dataset](https://gitlab.ewi.tudelft.nl/sspinellis/cse3000-sep)
- A GitHub API token

Installation (bash):
- `git clone https://github.com/timraay/pepgraph.git`
- `export DB_PATH=${DB_PATH}` (replace `${DB_PATH}`)
- `export CUTOFF_DATE=2026-01-01T00:00:00`

Running:
- `uv run pepgraph graph norm python -o out.png` (Export graph of PEPs' NDM process)
- `uv run pepgraph graph prac python -o out.png` (Export graph of PEPs' PDM process)
- `uv run pepgraph ged python -o out.png` (Export histogram of PEPs' GED over time)

Available projects:
- `python` (PEPs)
- `java` (JEPs)
- `javascript` (ECMAScript proposals)
- `cpp` (ISO C++ standardization process)
- `rust` (Rust RFCs)
- `kotlin` (KEEP)
- `swift` (Swift Evolution)
- `numpy` (NEPs)
- `pandas` (PDEPs)
- `kubernetes` (KEPs)

See `uv run pepgraph --help` for more options.
