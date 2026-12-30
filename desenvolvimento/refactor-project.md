---
name: refactor-project
description: Clean up and reorganize a whole existing project without changing its behaviour - delete unused imports, variables, methods, classes, files and dependencies; centralize duplicated code; tighten visibility (public that could be private, needless static); split large methods and classes along SOLID lines; and bring the folder structure to the user's standard, the one of PrismaAPI and PrismaWeb. Use whenever the user types /refactor-project or asks to "limpar o projeto", "analisar o projeto inteiro", "tirar o que não está sendo usado", "código morto", "código duplicado", "centralizar", "refatorar", "quebrar esse método", "seguir o SOLID", "organizar as pastas" or "padronizar a estrutura", even when they name a single folder or a single one of these problems. Not for hunting bugs in a diff (code-review), for a quick pass over code just written (simplify) or for writing new features.
---

# Refactor Project

## Responsibility

Leave an existing project smaller, clearer and organized the way the user organizes projects, with **exactly the same behaviour as before**.

The second half of that sentence is what makes the first half worth anything. A cleanup that changes one number in a report costs more than all the duplication it removed. When a simplification and the current behaviour disagree, the behaviour wins and the disagreement goes in the report.

Talk to the user in Brazilian Portuguese, including the report.

## What the user has already decided

- **Dead code that is proven dead is deleted without asking.** So are needless `public` and `static`.
- **Duplication, splitting of methods and classes, and folder moves go in the report first**, and are applied after the user picks.
- **The target folder structure is always the one of PrismaAPI and PrismaWeb**, also in a project that today uses another one. Do not ask whether to standardize; show the moves in the report with the rest.
- **No commit, push or PR until the user asks.** Then use `release-project`.

## Scope from the arguments

| Call | What to do |
|---|---|
| `/refactor-project` | The whole project in the current directory |
| `/refactor-project service/fatura` | Analyse and change only that folder, but search the whole project for usages |
| `/refactor-project relatório` | Report only; change nothing, not even dead code |
| `/refactor-project pastas` (or `duplicação`, `código morto`, `solid`) | Only that kind of problem |

If the current directory is not a project (the home folder, a folder of projects), ask which project before scanning.

## Read first

1. The project's `CLAUDE.md`. It records decisions the user already made, some of them against the "clean" option. An item marked "não reintroduza" or explaining why something looks odd is not a finding.
2. The conventions for the stack. They are the measure of "right" here, not generic best practice:
   - Java / Spring Boot: `references/java.md` and the `java-mvc-clean-architecture` skill
   - React / TypeScript: `references/web.md`; load `elite-web-experience` only if an approved change would alter what appears on screen, which a refactor should not do
   - Another stack: apply the workflow below with the project's own tools and layout, and say that the user's folder standard does not cover it
3. `git status` and the current branch.

## Workflow

### 1. Prepare

- If there are uncommitted changes, they are the user's work in progress. Say so and ask before mixing the refactor with them. For a report-only call, just carry on.
- On the default branch, create a branch, named the way the project's existing branches are named. On a work branch, stay there.
- Run the build and the tests **before touching anything**, and write down the result. Without that baseline, a test that was already failing looks like something you broke.
- Take a restore point before each stage. This one captures untracked files too and does not touch the user's index:

  ```bash
  I=$(mktemp -u); GIT_INDEX_FILE="$I" git add -A && GIT_INDEX_FILE="$I" git write-tree; rm -f "$I"
  ```

  It prints a tree id. To undo a stage, take a second one and apply the difference backwards: `git diff --binary <before> <after> | git apply -R`.

### 2. Scan

```bash
python -I <this skill>/scripts/varrer.py <project root> [subfolder] [--tudo]
```

It reads only, takes seconds, and lists candidates for every category, 25 per category unless `--tudo` is given. **It lists candidates, not verdicts**: it works on text, so it neither sees calls made by a framework nor understands meaning.

Then read the code. The script finds identical copies and long methods; it does not find two methods that do the same thing written differently, a class with three responsibilities, or a business rule in a controller. Those are the findings the user values most, and they only come from reading the largest classes, the ones with most dependencies, and the ones that share a subject.

### 3. Prove that dead code is dead

Before deleting anything, search the whole repository for the name: source, tests, YAML, XML, SQL, HTML, Docker, CI, docs. Then rule out the invisible callers listed in the reference of the stack (Spring, MapStruct, Jackson, JPA; dynamic CSS classes, lazy imports).

- Used only by its own test: it is dead in production. Delete both and say so, unless the test shows that it exists to be tested as a pure function extracted from a larger one that *is* used.
- Part of a contract (endpoint, JSON field, query param, `localStorage` key, environment variable, column): never dead by a search in one repository. The caller lives elsewhere. Report it.
- Cannot prove it: report it as "talvez sem uso" and leave it alone.

Deleting reveals more: a removed method leaves imports, a dependency and perhaps a whole class behind. Repeat until a scan brings nothing new.

### 4. Report

Apply the safe stage (dead code and visibility) first, then present the rest. Keep it to one screen; the user does not read long documents to approve something.

```markdown
**Já limpei:** 12 imports, 3 métodos e 1 classe sem uso; 5 métodos viraram private. Compila e os testes passam.

| # | Tipo | Onde | Proposta | Risco |
|---|---|---|---|---|
| 1 | Duplicação | `RelatorioService:206`, `RetrospectivaService:291` | Centralizar o fechamento do mês em `DataUtil` | Baixo |
| 2 | Classe grande | `InvestimentoService` (680 linhas) | Separar a evolução da carteira em `EvolucaoCarteiraService` | Médio |
| 3 | Pastas | 14 arquivos | `ganchos/` → `hooks/` | Baixo |

**Encontrei, mas não mexo:** possíveis bugs e contratos sem uso aparente.

Aplico todos, ou só alguns números?
```

Order by how much each one improves the project. Group repetitions of the same problem in one line. For folder moves, show the "from → to" of folders, not one line per file. If little was found, say the project is in good shape and stop; inflating the list wastes the user's time.

### 5. Apply in stages

From the safest to the most delicate, one kind of change at a time, because a failure then points at its cause:

1. Dead code and visibility
2. Duplication
3. Large methods, then large classes
4. Folders and names, last: a move touches many files and would bury the other changes in the diff

Move files with `git mv` and change nothing but package and import lines in the same step, so Git keeps the history of each file.

After each stage, compile and run the full tests. If a stage breaks something, fix the cause or undo that stage; never adjust a test's expectation to make a refactor pass, since the expectation is the behaviour you promised to keep. Tests that follow a renamed or moved class are renamed and moved with it.

Independent checks (backend tests and frontend typecheck, for example) can run in parallel. Two runs against the same database cannot.

### 6. Prove the behaviour is the same

Passing tests are necessary and often not enough. In the user's Java projects most tests only assert that a call does not throw, so a wrong total passes. For any stage that touched a calculation or a query, compare real responses, as described in the reference of the stack.

What could not be compared (writes, scheduled jobs, screens you did not open) is named in the final answer as not verified.

### 7. Close

- Scan again and confirm that what was approved is gone.
- Update the project's `CLAUDE.md` and `README.md` where they describe folders, classes or commands that changed.
- Answer in a few lines: what changed, how many lines and files fewer, what was verified and how, what was left. Then offer to publish.

## Judgement: SOLID without excess

The goal is code that is easier to read and change. A principle applied where it does not help makes it worse, and the user explicitly agreed with that limit.

- **Split a method** when it does several things that can be named. Length is a hint (past ~30 lines, look), not a verdict: a 40-line method that only assembles a response in order may be clearer whole. If the pieces would be called `parte1` or would need six parameters, do not split.
- **Split a class** when it has groups of methods that do not touch each other's dependencies, or changes for unrelated reasons. Name the new class after its responsibility, never `Helper` or `Manager`.
- **Centralize** when the copies express the *same rule*, so that a change to one must reach all. Two pieces of code that look alike by coincidence and will evolve apart stay apart. Before merging, compare the copies line by line: a small difference between them is often a rule, or a bug worth reporting.
- **Where shared code goes:** a pure function goes to `util/` or `utils/`; something that needs a repository or other services becomes a service that is injected; repeated visual structure becomes a component.
- **Do not create** an interface with a single implementation, a base class just to share two lines, a factory or a strategy where an `if` is enough.

## Never, as part of a refactor

- Change a route, JSON field, status code, error message, calculation, column, migration already applied, environment variable, `localStorage` key, or anything visible on screen. If the folder standard or the naming rules ask for one of these, report it as a separate task.
- Fix a bug silently. Report it with file and line; the user decides.
- Upgrade dependencies, add a library, linter or formatter.
- Touch generated or vendored files: `build/`, `dist/`, `node_modules/`, `target/`, wrappers, lock files (except as a result of removing a dependency).
