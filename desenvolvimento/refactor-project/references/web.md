# React / TypeScript

## Target structure

```
src/
  api/                      HTTP client and the API routes
  components/
    <recurso>/              components of one subject, with their .module.css and index.ts
    comum/                  used by several subjects
    graficos/  layout/  ui/ chart pieces; page frame; generic controls (Modal, CampoSelecao)
  constants/<recurso>/      constants and labels; environment only in constants/ambiente.ts
  hooks/                    generic hooks at the root, hooks of one subject in hooks/<recurso>/
  layouts/
  pages/<recurso>/          one page per route
  providers/
  routes/
  services/<recurso>/       thin layer over the API client
  styles/                   tokens and global styles
  types/
    dto/<recurso>/  enums/  comum/
  utils/                    pure functions, with the test beside them
```

Folder names of the first level are in English; subjects, files, components and functions are in Portuguese. The subject is singular, and matches the package of the same resource in the user's API when there is one.

| Found | Goes to |
|---|---|
| `componentes/` | `components/` |
| `paginas/` | `pages/` |
| `ganchos/` | `hooks/` |
| `servicos/` | `services/` |
| `modelos/` | `types/` |
| `estilos/` | `styles/` |
| `rotas/` | `routes/` |
| `provedores/` | `providers/` |
| `utilitarios/` | `utils/` |
| `configuracoes/`, `dados/` at the top level | `constants/`, after looking at what is inside: `dados/` may hold mocks or real data |
| `regras/` | keep `regras/<recurso>/` when it holds business rules of an app without an API; otherwise `utils/` |
| `mocks/`, `assets/` and other meaningful folders | keep them |

A folder that does not exist in the project is not created empty to complete the drawing.

### What a move breaks without the compiler noticing

- aliases in `vite.config.ts` and `tsconfig*.json`, the entry in `index.html`, `import()` and `import.meta.glob` with a path in a string
- `url(...)` and `composes: x from` in CSS
- paths in `package.json` scripts, Dockerfile, CI, and in a `video/` folder that imports from `src`
- on Windows, a rename that changes only upper or lower case passes locally and fails in the Linux build: do it in two `git mv` steps

## Invisible callers

- CSS classes built at runtime: `styles[variant]`, `` styles[`level${n}`] ``. A class of a module that is indexed that way is only dead after reading which values reach the index. `:global(...)` classes may be applied from another file, by name
- components loaded with `lazy(() => import(...))`, files read by glob
- `dataKey` in Recharts, query param keys, `localStorage` keys: strings that follow a contract
- names reexported by an `index.ts` barrel: a barrel is not a usage. Look for who imports from it
- an export used only by the test beside it is usually a pure function exported to be tested, while its own file uses it. That is not dead; leave the export
- a needless `export` on a name its own file uses is not dead code. When the project exports every `<Component>Props` or similar, that is its convention: leave it, and do not list it one by one
- types of `types/dto` that mirror the API: check against the API before removing

`npx tsc -b` (or the project's `typecheck`) with `noUnusedLocals` and `noUnusedParameters` already finds unused imports and locals. If the project does not enable them, pass them on the command line for the check instead of changing the configuration.

## What to look for beyond the script

- the same helper redeclared in several components (`movimentoReduzido`, `opcoesDeCategoria`)
- a hook that already exists in `hooks/` and is reimplemented by hand
- the same `useEffect` + `useState` trio in several pages: a hook
- a page that fetches, filters, computes and draws: move the computation to a pure function, the state to a hook, and the blocks of the screen to components
- a component calling `fetch`, a URL outside `api/`, a hex colour outside the tokens
- equal blocks of CSS in several modules: a shared component, not a global class

Two versions of a helper may differ on purpose: `matchMedia(...)` read at the moment of the click is not the same as a hook that rerenders when the preference changes. Keep each call with the behaviour it has today.

When extracting a component or hook, watch what does not show up in the types: `key`, the order of hooks, effect dependencies, identity of callbacks passed to memoized children, focus and animation that depend on the element staying mounted.

## Checks

| Stage | Command |
|---|---|
| After every change | the project's `typecheck` script |
| After every stage | `typecheck`, `test` and `build`, whichever exist |

The result must look the same. For each screen whose components or CSS changed, compare a screenshot from before with one from after, in light and dark, desktop and mobile width, with the same data. A difference means the refactor changed something: fix it, do not present it as an improvement. The rule of showing images of ideas before coding applies to visual changes, and here there are none.
