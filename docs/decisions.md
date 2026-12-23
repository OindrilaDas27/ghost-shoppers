# Decisions

## 1. Use Python for the simulation

**Context:** The work is mostly statistics: drawing random numbers, modelling
choices and comparing outcomes.

**Decision:** Write the simulation in Python 3.12 with NumPy.

**Alternatives:** Java, which would match the Spring Boot API planned for
later, or R, which is strong in statistics.

**Trade-offs:** Python has mature statistics tools and is quick to change.
Plain Python loops are slow, so heavy work may need NumPy array operations. A
Java API later will mean a second language and a boundary between the two.

## 2. Start in memory

**Context:** Milestone 1 is a small command-line simulation. The same config
and seed should reproduce a run, so there is little need to save one yet.

**Decision:** Keep all state in memory. Postgres is the planned database once
runs need saving.

**Alternatives:** Postgres from the start, SQLite, or files on disk.

**Trade-offs:** There is nothing to install or migrate, and tests stay simple.
In return, results disappear when the process ends, past runs cannot be
queried, and a run must fit in memory.
